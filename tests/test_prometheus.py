from backend.telemetry.prometheus import PrometheusClient


def test_storefront_metrics_are_in_research_snapshot(monkeypatch):
    client = PrometheusClient("http://localhost:9090")

    responses = {
        'probe_success{job="online-boutique-storefront"}': [
            {"metric": {"job": "online-boutique-storefront"},
             "value": [1, "1"]}
        ],
        'probe_http_status_code{job="online-boutique-storefront"}': [
            {"metric": {"job": "online-boutique-storefront"},
             "value": [1, "200"]}
        ],
        'probe_duration_seconds{job="online-boutique-storefront"}': [
            {"metric": {"job": "online-boutique-storefront"},
             "value": [1, "0.02"]}
        ],
    }

    def fake_query(promql):
        if promql in responses:
            return responses[promql]
        if "node_cpu_seconds_total" in promql:
            return []
        if "node_memory_MemAvailable_bytes" in promql:
            return []
        if 'kube_pod_info' in promql:
            return []
        if "kube_pod_status_phase" in promql:
            return []
        if promql == "count(up)":
            return [{"value": [1, "19"]}]
        if promql == "sum(up)":
            return [{"value": [1, "19"]}]
        raise AssertionError(f"Unexpected Prometheus query: {promql}")

    monkeypatch.setattr(client, "query", fake_query)

    snapshot = client.research_snapshot("proactive-recovery-lab")

    assert snapshot["storefront"]["available"] is True
    assert snapshot["storefront"]["http_status_code"] == 200
    assert snapshot["storefront"]["response_time_seconds"] == 0.02
    assert snapshot["storefront"]["monitoring_status"] == "healthy"


def test_storefront_missing_metrics_are_not_reported_as_zero(monkeypatch):
    client = PrometheusClient("http://localhost:9090")

    def fake_query(promql):
        if "node_cpu_seconds_total" in promql:
            return []
        if "node_memory_MemAvailable_bytes" in promql:
            return []
        if 'kube_pod_info' in promql or "kube_pod_status_phase" in promql:
            return []
        if promql in (
            'probe_success{job="online-boutique-storefront"}',
            'probe_http_status_code{job="online-boutique-storefront"}',
            'probe_duration_seconds{job="online-boutique-storefront"}',
        ):
            return []
        if promql == "count(up)":
            return [{"value": [1, "19"]}]
        if promql == "sum(up)":
            return [{"value": [1, "19"]}]
        raise AssertionError(f"Unexpected Prometheus query: {promql}")

    monkeypatch.setattr(client, "query", fake_query)

    snapshot = client.research_snapshot("proactive-recovery-lab")

    assert snapshot["storefront"]["available"] is None
    assert snapshot["storefront"]["http_status_code"] is None
    assert snapshot["storefront"]["response_time_seconds"] is None
    assert snapshot["storefront"]["monitoring_status"] == "no_data"


def test_range_points_averages_series_by_timestamp():
    result = [
        {
            "metric": {"instance": "node-a"},
            "values": [[100, "20"], [115, "40"]],
        },
        {
            "metric": {"instance": "node-b"},
            "values": [[100, "40"], [115, "60"]],
        },
    ]

    points = PrometheusClient.range_points(result)

    assert points == [(100.0, 30.0), (115.0, 50.0)]


def test_research_features_uses_historical_samples(monkeypatch):
    client = PrometheusClient("http://localhost:9090")

    def fake_range_query(promql, start, end, step):
        return [{
            "metric": {},
            "values": [
                [start, "10"],
                [start + 15, "20"],
                [start + 30, "30"],
            ],
        }]

    monkeypatch.setattr(client, "query_range", fake_range_query)

    result = client.research_features(
        "proactive-recovery-lab", 100, 130, 15
    )

    assert result["source"] == "prometheus"
    assert result["sample_counts"]["cpu_percent"] == 3
    assert result["features"]["cpu_percent_mean"] == 20.0
    assert result["features"]["cpu_percent_maximum"] == 30.0
    assert result["features"]["cpu_percent_last"] == 30.0
    assert result["features"]["cpu_percent_slope"] == 2 / 3


def test_research_timeseries_returns_timestamped_samples(monkeypatch):
    from datetime import datetime, timezone

    client = PrometheusClient("http://localhost:9090")

    def fake_range_query(promql, start, end, step):
        return [{
            "metric": {},
            "values": [
                [start, "10"],
                [start + 15, "20"],
            ],
        }]

    monkeypatch.setattr(client, "query_range", fake_range_query)

    result = client.research_timeseries(
        "proactive-recovery-lab", 100, 130, 15
    )

    assert result["source"] == "prometheus"
    assert result["namespace"] == "proactive-recovery-lab"
    assert result["sample_counts"]["cpu_percent"] == 2

    cpu_points = result["timeseries"]["cpu_percent"]
    assert len(cpu_points) == 2
    assert cpu_points[0]["value"] == 10.0
    assert cpu_points[1]["value"] == 20.0
    assert cpu_points[0]["timestamp"] == datetime.fromtimestamp(
        100, timezone.utc
    ).isoformat()
