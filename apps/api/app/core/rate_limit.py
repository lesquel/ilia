"""A fixed-window rate limiter for the endpoints that hand out credentials.

**What this is for.** `argon2` makes each login attempt expensive on purpose,
but nothing stopped an attacker from making millions of them against teachers'
accounts. This closes that.

**What it is not (without Redis).** When `ILIA_REDIS_URL` is empty, counts live
in this process's memory, so N replicas allow N times the limit. Set
`ILIA_REDIS_URL` for a shared sliding window backed by Redis sorted sets.
"""

import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from threading import Lock
from typing import Literal, Protocol

import redis

from app.core.config import Settings
from app.shared.errors import QuotaExceededError

# Atomic sliding-window check: trim, count, maybe add. Runs server-side so N API
# replicas cannot each grant `limit` attempts against the same key.
_REDIS_CHECK_SCRIPT = """
local key = KEYS[1]
local moment = tonumber(ARGV[1])
local cutoff = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local ttl_seconds = tonumber(ARGV[4])
local member = ARGV[5]

redis.call('ZREMRANGEBYSCORE', key, '-inf', cutoff)
local count = redis.call('ZCARD', key)
if count >= limit then
    local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
    local oldest_score = moment
    if oldest and oldest[2] then
        oldest_score = tonumber(oldest[2])
    end
    return {0, oldest_score}
end
redis.call('ZADD', key, moment, member)
redis.call('EXPIRE', key, ttl_seconds)
return {1, moment}
"""


class RateLimiter(Protocol):
    """What auth throttling needs. In-process or Redis-backed."""

    def check(self, key: str, *, now: float | None = None) -> None: ...

    def reset(self, key: str) -> None: ...

    def prune(self, *, now: float | None = None) -> None: ...


class RateLimitedError(QuotaExceededError):
    """Too many attempts from one source in too little time.

    A `QuotaExceededError` rather than a new branch in the status map: both
    mean "you may not do that again yet", and both are a 429.
    """

    code = "too_many_attempts"

    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__("Too many attempts. Try again in a moment")
        self.retry_after_seconds = retry_after_seconds


@dataclass
class SlidingWindowLimiter:
    """At most `limit` events per `window_seconds`, per key.

    A sliding window rather than a fixed one: with fixed windows an attacker
    gets `limit` attempts at 11:59:59 and `limit` more at 12:00:00, which is
    twice the rate the number promises.
    """

    limit: int
    window_seconds: float
    _hits: dict[str, deque[float]] = field(default_factory=dict)
    _lock: Lock = field(default_factory=Lock)

    def check(self, key: str, *, now: float | None = None) -> None:
        """Record an attempt, or raise if the key is over its limit."""
        moment = time.monotonic() if now is None else now

        with self._lock:
            window = self._hits.setdefault(key, deque())

            cutoff = moment - self.window_seconds
            while window and window[0] <= cutoff:
                window.popleft()

            if len(window) >= self.limit:
                retry_after = max(1, int(window[0] + self.window_seconds - moment) + 1)
                raise RateLimitedError(retry_after)

            window.append(moment)

            # Without this the dict grows one entry per address seen, for ever.
            if not window:
                self._hits.pop(key, None)

    def reset(self, key: str) -> None:
        """Forget a key's history.

        Called after a successful login: someone who mistyped their password
        four times and then got it right should not be one attempt away from a
        lockout for the next fifteen minutes.
        """
        with self._lock:
            self._hits.pop(key, None)

    def prune(self, *, now: float | None = None) -> None:
        """Drop keys with no recent activity, so memory tracks live traffic."""
        moment = time.monotonic() if now is None else now
        cutoff = moment - self.window_seconds

        with self._lock:
            for key in [k for k, w in self._hits.items() if not w or w[-1] <= cutoff]:
                self._hits.pop(key, None)


@dataclass
class RedisSlidingWindowLimiter:
    """Same contract as `SlidingWindowLimiter`, backed by Redis sorted sets.

    Uses wall-clock time (`time.time`) so limits align across replicas. The auth
    routes call `check` synchronously, so this uses the blocking Redis client,
    not `redis.asyncio`.
    """

    limit: int
    window_seconds: float
    client: redis.Redis
    key_prefix: str = "ilia:rl"
    # `False` means this Redis (e.g. fakeredis in tests) has no Lua — use a pipeline.
    _check_sha: str | Literal[False] | None = field(default=None, init=False, repr=False)

    def _full_key(self, key: str) -> str:
        return f"{self.key_prefix}:{key}"

    def _lua_sha(self) -> str | None:
        if self._check_sha is False:
            return None
        if self._check_sha is None:
            try:
                self._check_sha = self.client.script_load(_REDIS_CHECK_SCRIPT)
            except redis.ResponseError:
                self._check_sha = False
                return None
        return self._check_sha

    def _raise_if_over(self, rk: str, moment: float) -> None:
        count = self.client.zcard(rk)
        if count < self.limit:
            return
        oldest = self.client.zrange(rk, 0, 0, withscores=True)
        oldest_score = float(oldest[0][1]) if oldest else moment
        retry_after = max(1, int(oldest_score + self.window_seconds - moment) + 1)
        raise RateLimitedError(retry_after)

    def check(self, key: str, *, now: float | None = None) -> None:
        moment = time.time() if now is None else now
        cutoff = moment - self.window_seconds
        member = f"{moment}:{uuid.uuid4().hex}"
        ttl_seconds = max(1, int(self.window_seconds) + 1)
        rk = self._full_key(key)

        sha = self._lua_sha()
        if sha is not None:
            allowed, oldest_or_moment = self.client.evalsha(
                sha,
                1,
                rk,
                str(moment),
                str(cutoff),
                str(self.limit),
                str(ttl_seconds),
                member,
            )
            if int(allowed) == 0:
                oldest = float(oldest_or_moment)
                retry_after = max(1, int(oldest + self.window_seconds - moment) + 1)
                raise RateLimitedError(retry_after)
            return

        # Fakeredis and other minimal clients: same window semantics, not atomic
        # across replicas — acceptable in tests only; production Redis uses Lua.
        self.client.zremrangebyscore(rk, "-inf", cutoff)
        self._raise_if_over(rk, moment)
        self.client.zadd(rk, {member: moment})
        self.client.expire(rk, ttl_seconds)

    def reset(self, key: str) -> None:
        self.client.delete(self._full_key(key))

    def prune(self, *, now: float | None = None) -> None:
        """Drop expired members; delete keys with nothing left in the window."""
        moment = time.time() if now is None else now
        cutoff = moment - self.window_seconds
        pattern = f"{self.key_prefix}:*"

        for full_key in self.client.scan_iter(match=pattern, count=100):
            self.client.zremrangebyscore(full_key, "-inf", cutoff)
            if self.client.zcard(full_key) == 0:
                self.client.delete(full_key)


def build_sliding_window_limiter(
    settings: Settings,
    *,
    limit: int,
    window_seconds: float,
    key_prefix: str = "ilia:rl:auth",
) -> RateLimiter:
    """In-process limiter when `ILIA_REDIS_URL` is empty; shared Redis otherwise."""
    url = settings.redis_url.strip()
    if url:
        client = redis.Redis.from_url(url, decode_responses=True)
        return RedisSlidingWindowLimiter(
            limit=limit,
            window_seconds=window_seconds,
            client=client,
            key_prefix=key_prefix,
        )
    return SlidingWindowLimiter(limit=limit, window_seconds=window_seconds)
