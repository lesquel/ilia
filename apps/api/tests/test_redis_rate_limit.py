"""Redis-backed sliding window limiter (fakeredis, no external broker)."""

import pytest
from fakeredis import FakeRedis

from app.core.rate_limit import RateLimitedError, RedisSlidingWindowLimiter


class TestRedisSlidingWindow:
    def test_allows_up_to_the_limit_then_refuses(self) -> None:
        limiter = RedisSlidingWindowLimiter(
            limit=3,
            window_seconds=60,
            client=FakeRedis(decode_responses=True),
            key_prefix="test:rl",
        )

        for _ in range(3):
            limiter.check("a", now=1_000.0)

        with pytest.raises(RateLimitedError):
            limiter.check("a", now=1_000.0)

    def test_reset_clears_the_key(self) -> None:
        limiter = RedisSlidingWindowLimiter(
            limit=1,
            window_seconds=60,
            client=FakeRedis(decode_responses=True),
            key_prefix="test:rl",
        )
        limiter.check("a", now=100.0)
        limiter.reset("a")
        limiter.check("a", now=101.0)

    def test_keys_do_not_share_a_budget(self) -> None:
        limiter = RedisSlidingWindowLimiter(
            limit=1,
            window_seconds=60,
            client=FakeRedis(decode_responses=True),
            key_prefix="test:rl",
        )
        limiter.check("a", now=100.0)
        limiter.check("b", now=100.0)
