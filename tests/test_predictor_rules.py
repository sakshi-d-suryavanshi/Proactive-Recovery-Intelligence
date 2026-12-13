from backend.predictor.rules import evaluate_rules


def test_normal_features_produce_healthy_status():
    features = {
        "cpu_percent_last": 30.0,
        "memory_percent_last": 40.0,
        "storefront_available_last": 1.0,
        "storefront_response_ms_last": 20.0,
    }

    result = evaluate_rules(features)

    assert result["status"] == "healthy"
    assert result["warnings"] == []
    assert result["recovery_executed"] is False


def test_high_cpu_produces_explainable_warning():
    features = {
        "cpu_percent_last": 90.0,
        "memory_percent_last": 40.0,
        "storefront_available_last": 1.0,
        "storefront_response_ms_last": 20.0,
    }

    result = evaluate_rules(features)

    assert result["status"] == "warning"
    assert result["warnings"][0]["failure_type"] == "high_cpu_utilization"
    assert result["warnings"][0]["observed_value"] == 90.0


def test_unavailable_storefront_produces_warning():
    features = {
        "cpu_percent_last": 30.0,
        "memory_percent_last": 40.0,
        "storefront_available_last": 0.0,
        "storefront_response_ms_last": 20.0,
    }

    result = evaluate_rules(features)

    assert result["status"] == "warning"
    assert result["warnings"][0]["failure_type"] == "storefront_unavailable"


def test_missing_features_are_not_reported_as_healthy():
    result = evaluate_rules({
        "cpu_percent_last": None,
    })

    assert result["status"] == "insufficient_data"
    assert result["probability"] is None
