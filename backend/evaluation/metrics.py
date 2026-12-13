"""Evaluation metrics based only on independently labelled episode records."""

import json
from datetime import datetime
from statistics import mean, median


def _timestamp_seconds(value):
    """Parse an ISO-8601 timestamp into Unix seconds."""
    return datetime.fromisoformat(value).timestamp()


def evaluate_prediction_events(database):
    """Calculate binary classification metrics from matched records.

    Prediction and outcome records are matched by episode_id and failure_type.
    Unmatched records are excluded from all classification metrics.
    """
    with database.connect() as connection:
        pairs = connection.execute(
            """
            SELECT
                p.episode_id,
                p.failure_type,
                p.predicted,
                p.predicted_at,
                p.source AS prediction_source,
                p.evidence_json AS prediction_evidence,
                o.occurred,
                o.observed_at,
                o.source AS outcome_source,
                o.evidence_json AS outcome_evidence
            FROM prediction_events AS p
            INNER JOIN observed_outcomes AS o
                ON p.episode_id = o.episode_id
                AND p.failure_type = o.failure_type
            ORDER BY p.episode_id, p.failure_type
            """
        ).fetchall()

        unmatched_predictions = connection.execute(
            """
            SELECT COUNT(*)
            FROM prediction_events AS p
            LEFT JOIN observed_outcomes AS o
                ON p.episode_id = o.episode_id
                AND p.failure_type = o.failure_type
            WHERE o.id IS NULL
            """
        ).fetchone()[0]

        unmatched_outcomes = connection.execute(
            """
            SELECT COUNT(*)
            FROM observed_outcomes AS o
            LEFT JOIN prediction_events AS p
                ON p.episode_id = o.episode_id
                AND p.failure_type = o.failure_type
            WHERE p.id IS NULL
            """
        ).fetchone()[0]

    counts = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    delays = []

    for pair in pairs:
        predicted = bool(pair["predicted"])
        occurred = bool(pair["occurred"])

        if predicted and occurred:
            counts["tp"] += 1
            delay = (
                _timestamp_seconds(pair["observed_at"])
                - _timestamp_seconds(pair["predicted_at"])
            )
            delays.append(delay)
        elif predicted and not occurred:
            counts["fp"] += 1
        elif not predicted and occurred:
            counts["fn"] += 1
        else:
            counts["tn"] += 1

    tp, fp = counts["tp"], counts["fp"]
    fn, tn = counts["fn"], counts["tn"]

    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    false_positive_rate = (
        fp / (fp + tn) if fp + tn else None
    )

    return {
        "status": "ok" if pairs else "insufficient_data",
        "method": "episode_failure_type_matched_binary_evaluation",
        "matched_pairs": len(pairs),
        "unmatched_predictions": unmatched_predictions,
        "unmatched_outcomes": unmatched_outcomes,
        "confusion_matrix": counts,
        "metrics": {
            "precision": precision,
            "recall": recall,
            "false_positive_rate": false_positive_rate,
            "mean_detection_delay_seconds": mean(delays) if delays else None,
            "median_detection_delay_seconds": median(delays) if delays else None,
            "detection_delay_samples": len(delays),
        },
        "notes": [
            "Only independently recorded, matched prediction/outcome pairs are evaluated.",
            "Unmatched records are excluded from classification metrics.",
            "A negative detection delay means the prediction was recorded after the observed outcome.",
            "Null metrics indicate that their required denominator or samples are unavailable.",
            "These metrics do not establish calibrated failure probabilities or causal recovery effectiveness.",
        ],
    }
