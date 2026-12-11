"""Prometheus metrics shared across the process.

Defined at import time so every `create_app` call records into the same
registry without re-registering collectors.
"""

from prometheus_client import Counter, Gauge, Histogram

HTTP_REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "status"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "status"],
)

EVALUATION_QUEUE_PENDING = Gauge(
    "evaluation_queue_pending",
    "Evaluation jobs waiting in the queue broker",
)

EVALUATIONS_COMPLETED_TOTAL = Counter(
    "evaluations_completed_total",
    "Evaluations that finished with a persisted score",
)

LLM_INPUT_TOKENS_TOTAL = Counter(
    "llm_input_tokens_total",
    "Input tokens recorded for graded submissions",
)

LLM_OUTPUT_TOKENS_TOTAL = Counter(
    "llm_output_tokens_total",
    "Output tokens recorded for graded submissions",
)


def record_http_request(*, method: str, status: int, duration_seconds: float) -> None:
    status_label = str(status)
    HTTP_REQUEST_DURATION.labels(method=method, status=status_label).observe(duration_seconds)
    HTTP_REQUESTS_TOTAL.labels(method=method, status=status_label).inc()


def record_evaluation_completed(
    *,
    input_tokens: int,
    output_tokens: int,
) -> None:
    EVALUATIONS_COMPLETED_TOTAL.inc()
    if input_tokens > 0:
        LLM_INPUT_TOKENS_TOTAL.inc(input_tokens)
    if output_tokens > 0:
        LLM_OUTPUT_TOKENS_TOTAL.inc(output_tokens)
