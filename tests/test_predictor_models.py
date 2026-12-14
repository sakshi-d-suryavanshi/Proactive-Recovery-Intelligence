from backend.predictor.models import ThresholdPredictor, TrendPredictor


def test_threshold_predictor_does_not_claim_calibrated_probability():
    predictor = ThresholdPredictor([
        ("high_cpu", "cpu_percent", 85.0),
    ])

    result = predictor.predict({"cpu_percent_last": 90.0})

    assert result["failure_type"] == "high_cpu"
    assert result["probability"] is None
    assert result["triggered"] is True
    assert result["prediction_method"] == "threshold_rule"


def test_threshold_predictor_returns_no_trigger_for_normal_features():
    predictor = ThresholdPredictor([
        ("high_cpu", "cpu_percent", 85.0),
    ])

    result = predictor.predict({"cpu_percent_last": 40.0})

    assert result["failure_type"] is None
    assert result["probability"] is None
    assert result["triggered"] is False


def test_trend_predictor_does_not_claim_calibrated_probability():
    predictor = TrendPredictor([
        ("rising_cpu", "cpu_percent_slope", 2.0),
    ])

    result = predictor.predict({"cpu_percent_slope": 3.0})

    assert result["failure_type"] == "rising_cpu"
    assert result["probability"] is None
    assert result["triggered"] is True
    assert result["prediction_method"] == "trend_rule"


def test_trend_predictor_returns_no_trigger_for_normal_trend():
    predictor = TrendPredictor([
        ("rising_cpu", "cpu_percent_slope", 2.0),
    ])

    result = predictor.predict({"cpu_percent_slope": 0.5})

    assert result["failure_type"] is None
    assert result["probability"] is None
    assert result["triggered"] is False
