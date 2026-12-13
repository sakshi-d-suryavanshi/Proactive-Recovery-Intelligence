from backend.api.app import create_app
from backend.storage.db import Database
def test_health_and_validation(tmp_path):
 app=create_app(Database(str(tmp_path/"api.db"))); client=app.test_client()
 assert client.get("/api/health").status_code==200
 assert client.post("/api/experiments/validate",json={}).status_code==400
 assert client.post("/api/experiments/validate",json={"scenario":"F1","workload":"steady","seed":1}).json["valid"] is True


def test_research_features_endpoint(monkeypatch, tmp_path):
    import backend.api.app as api_module

    class FakePrometheusClient:
        def __init__(self, base_url):
            pass

        def research_features(self, namespace, start, end, step):
            return {
                "source": "prometheus",
                "namespace": namespace,
                "sample_counts": {"cpu_percent": 3},
                "features": {"cpu_percent_last": 30.0},
            }

    monkeypatch.setattr(
        api_module, "PrometheusClient", FakePrometheusClient
    )

    app = api_module.create_app(
        Database(str(tmp_path / "research-api.db"))
    )
    client = app.test_client()

    response = client.get("/api/research/features")

    assert response.status_code == 200
    assert response.json["source"] == "prometheus"
    assert response.json["features"]["cpu_percent_last"] == 30.0

    invalid = client.get(
        "/api/research/features?window_seconds=30"
    )
    assert invalid.status_code == 400
