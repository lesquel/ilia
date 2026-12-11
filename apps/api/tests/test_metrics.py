"""Prometheus metrics exposition."""

from fastapi.testclient import TestClient


def test_metrics_returns_prometheus_text_without_a_database(client: TestClient) -> None:
    # Middleware records a request only after the handler returns, so /metrics
    # cannot include its own scrape in the same response body.
    client.get("/health")
    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    body = response.text
    assert "http_requests_total" in body
    assert "http_request_duration_seconds" in body
    assert "evaluation_queue_pending" in body
    assert "evaluations_completed_total" in body
    assert 'http_requests_total{method="GET",status="200"}' in body
