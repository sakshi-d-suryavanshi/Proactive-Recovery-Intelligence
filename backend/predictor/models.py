"""Prediction baselines and HistGradientBoosting training utilities."""

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.utils.class_weight import compute_sample_weight


class ThresholdPredictor:
    """Threshold-based warning baseline, not a probability estimator."""

    def __init__(self, thresholds):
        self.thresholds = thresholds

    def predict(self, features):
        for failure, signal, threshold in self.thresholds:
            value = features.get(signal + "_last")
            if value is not None and value >= threshold:
                return {
                    "failure_type": failure,
                    "probability": None,
                    "lead_time_seconds": None,
                    "triggered": True,
                    "prediction_method": "threshold_rule",
                }

        return {
            "failure_type": None,
            "probability": None,
            "lead_time_seconds": None,
            "triggered": False,
            "prediction_method": "threshold_rule",
        }


class TrendPredictor:
    """Trend-rule warning baseline, not a probability estimator."""

    def __init__(self, rules):
        self.rules = rules

    def predict(self, features):
        for failure, key, threshold in self.rules:
            value = features.get(key)
            if value is not None and value >= threshold:
                return {
                    "failure_type": failure,
                    "probability": None,
                    "lead_time_seconds": None,
                    "triggered": True,
                    "prediction_method": "trend_rule",
                }

        return {
            "failure_type": None,
            "probability": None,
            "lead_time_seconds": None,
            "triggered": False,
            "prediction_method": "trend_rule",
        }


def train_classifier(X, y):
    """Train helper; caller MUST split by episode before calling.

    No synthetic research data is used.
    """
    if len(set(y)) < 2:
        raise ValueError("Training requires at least two classes")

    model = make_pipeline(
        SimpleImputer(strategy="median", add_indicator=True),
        HistGradientBoostingClassifier(
            max_iter=100,
            learning_rate=0.08,
            l2_regularization=1.0,
            random_state=42,
        ),
    )
    weights = compute_sample_weight(class_weight="balanced", y=y)
    model.fit(
        np.asarray(X, dtype=float),
        y,
        histgradientboostingclassifier__sample_weight=weights,
    )
    return model
