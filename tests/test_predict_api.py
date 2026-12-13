import backend.api.app as api_module
from backend.storage.db import Database


def test_prediction_endpoint_uses_prometheus_features(monkeypatch, tmp_path):
    def fake_features(self, namespace, start, end, step):
        return {
            "source": "prometheus",
            "namespace": namespace,
            "window_start": "2026-12-13T09:00:00+00:00",
            "window_end": "2026-12-13T09:05:00+00:00",
            "step_seconds": step,
            "sample_counts": {"cpu_percent": 21},
            "features": {
                "cpu_percent_last": 92.0,
                "memory_percent_last": 40.0,
                "storefront_available_last": 1.0,
                "storefront_response_ms_last": 20.0,
            },
        }

    monkeypatch.setattr(
        api_module.PrometheusClient,
        "research_features",
        fake_features,
    )

    app = api_module.create_app(
        Database(str(tmp_path / "prediction-api.db"))
    )
    client = app.test_client()

    response = client.get("/api/research/predict")

    assert response.status_code == 200
    assert response.json["source"] == "prometheus"
    assert response.json["prediction"]["status"] == "warning"
    assert (
        response.json["prediction"]["warnings"][0]["failure_type"]
        == "high_cpu_utilization"
    )
    assert response.json["prediction"]["recovery_executed"] is False


def test_prediction_endpoint_rejects_invalid_window(tmp_path):
    app = api_module.create_app(
        Database(str(tmp_path / "prediction-invalid.db"))
    )
    client = app.test_client()

    response = client.get(
        "/api/research/predict?window_seconds=30"
    )

    assert response.status_code == 400


def test_timeseries_endpoint_returns_prometheus_data(monkeypatch, tmp_path):
    def fake_timeseries(self, namespace, start, end, step):
        return {
            "source": "prometheus",
            "namespace": namespace,
            "step_seconds": step,
            "sample_counts": {"cpu_percent": 2},
            "timeseries": {
                "cpu_percent": [
                    {"timestamp": "2026-12-13T09:00:00+00:00", "value": 10.0},
                    {"timestamp": "2026-12-13T09:00:15+00:00", "value": 20.0},
                ]
            },
        }

    monkeypatch.setattr(
        api_module.PrometheusClient,
        "research_timeseries",
        fake_timeseries,
    )

    app = api_module.create_app(
        Database(str(tmp_path / "timeseries-api.db"))
    )
    client = app.test_client()

    response = client.get(
        "/api/research/timeseries?window_seconds=300&step_seconds=15"
    )

    assert response.status_code == 200
    assert response.json["source"] == "prometheus"
    assert response.json["sample_counts"]["cpu_percent"] == 2
    assert len(response.json["timeseries"]["cpu_percent"]) == 2


def test_timeseries_endpoint_rejects_invalid_window(tmp_path):
    app = api_module.create_app(
        Database(str(tmp_path / "timeseries-invalid.db"))
    )
    client = app.test_client()

    response = client.get(
        "/api/research/timeseries?window_seconds=30"
    )

    assert response.status_code == 400


def test_timeseries_endpoint_rejects_invalid_step(tmp_path):
    app = api_module.create_app(
        Database(str(tmp_path / "timeseries-step-invalid.db"))
    )
    client = app.test_client()

    response = client.get(
        "/api/research/timeseries?step_seconds=2"
    )

    assert response.status_code == 400
