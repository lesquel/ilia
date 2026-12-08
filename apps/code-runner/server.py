"""Sandbox HTTP mínimo: python, node y php, sin red de aplicación."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LANGUAGES = {
    "python": ("python3", ".py"),
    "javascript": ("node", ".js"),
    "php": ("php", ".php"),
}


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n").strip()


def execute(payload: dict) -> tuple[int, dict]:
    language = payload.get("language", "")
    if language not in LANGUAGES:
        return 400, {"error": "language_unsupported", "language": language}
    binary, suffix = LANGUAGES[language]
    if shutil.which(binary) is None and not (language == "python" and shutil.which("python")):
        binary = "python" if language == "python" and shutil.which("python") else binary
    code = payload.get("code", "")
    tests = payload.get("tests") or [{"id": 0, "stdin": "", "expected_stdout": None, "visibility": "public"}]
    limit = max(1, int((payload.get("limits") or {}).get("time_ms", 3000))) / 1000
    started = time.perf_counter()
    results = []
    passed = failed = 0
    timed_out = False
    with tempfile.TemporaryDirectory(prefix="ilia-run-") as directory:
        path = os.path.join(directory, "main" + suffix)
        body = code
        if language == "php" and not code.lstrip().startswith("<?"):
            body = "<?php\n" + code
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(body)
        for test in tests:
            try:
                completed = subprocess.run(
                    [binary, path],
                    input=test.get("stdin") or "",
                    text=True,
                    capture_output=True,
                    timeout=limit,
                    cwd=directory,
                    env={"PATH": os.environ.get("PATH", ""), "PYTHONNOUSERSITE": "1"},
                )
                out = normalize(completed.stdout)
                expected = test.get("expected_stdout")
                ok = completed.returncode == 0 if expected is None else out == normalize(str(expected)) and completed.returncode == 0
            except subprocess.TimeoutExpired:
                timed_out = True
                ok = False
                out = ""
            passed += int(ok)
            failed += int(not ok)
            hidden = test.get("visibility") == "hidden"
            results.append({"id": test.get("id", 0), "name": test.get("name", "caso"), "visibility": test.get("visibility", "public"), "passed": ok, "stdout": "" if hidden else out})
            if timed_out:
                break
    return 200, {
        "status": "timed_out" if timed_out else ("passed" if failed == 0 else "failed"),
        "language": language,
        "timed_out": timed_out,
        "duration_ms": int((time.perf_counter() - started) * 1000),
        "passed": passed,
        "failed": failed,
        "results": results,
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/v1/languages":
            self._send(200, {"languages": list(LANGUAGES)})
            return
        self._send(404, {"error": "not_found"})

    def do_POST(self) -> None:
        if self.path != "/v1/execute":
            self._send(404, {"error": "not_found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")
        status, body = execute(payload)
        self._send(status, body)

    def _send(self, status: int, body: dict) -> None:
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, fmt: str, *args) -> None:
        return


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8099"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
