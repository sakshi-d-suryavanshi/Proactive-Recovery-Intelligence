"""Prediction baselines and HistGradientBoosting training utilities."""

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.model_selection import GroupShuffleSplit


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


def split_episode_indices(episode_ids, test_size=0.2, random_state=42):
    """Return train/test row indices without splitting an episode across sets."""
    groups = np.asarray(episode_ids)

    if groups.ndim != 1 or len(groups) < 2:
        raise ValueError("episode_ids must contain at least two rows")
    if any(group is None for group in groups):
        raise ValueError("episode_ids cannot contain None")
    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1")
    if len(np.unique(groups)) < 2:
        raise ValueError("At least two distinct episodes are required")

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=test_size,
        random_state=random_state,
    )
    train_indices, test_indices = next(
        splitter.split(np.zeros(len(groups)), groups=groups)
    )

    return train_indices, test_indices
