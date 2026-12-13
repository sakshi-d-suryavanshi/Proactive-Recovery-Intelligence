"""Explainable, observe-only operational warning rules.

Thresholds are provisional demonstration values. They are not
calibrated failure probabilities or validated research thresholds.
"""


RULES = [
    {
        "signal": "cpu_percent_last",
        "failure_type": "high_cpu_utilization",
        "threshold": 85.0,
        "operator": ">=",
        "unit": "%",
        "reason": "Average CPU utilization has reached the warning threshold.",
    },
    {
        "signal": "memory_percent_last",
        "failure_type": "high_memory_utilization",
        "threshold": 90.0,
        "operator": ">=",
        "unit": "%",
        "reason": "Average memory utilization has reached the warning threshold.",
    },
    {
        "signal": "storefront_available_last",
        "failure_type": "storefront_unavailable",
        "threshold": 1.0,
        "operator": "<",
        "unit": "availability",
        "reason": "The monitored Online Boutique storefront probe is failing.",
    },
    {
        "signal": "storefront_response_ms_last",
        "failure_type": "high_storefront_probe_latency",
        "threshold": 1000.0,
        "operator": ">=",
        "unit": "ms",
        "reason": "The synthetic storefront HTTP probe has reached the latency warning threshold.",
    },
]


def evaluate_rules(features):
    """Evaluate current telemetry features without executing recovery actions."""
    warnings = []
    missing_signals = []

    for rule in RULES:
        value = features.get(rule["signal"])

        if value is None:
            missing_signals.append(rule["signal"])
            continue

        triggered = (
            value >= rule["threshold"]
            if rule["operator"] == ">="
            else value < rule["threshold"]
        )

        if triggered:
            warnings.append({
                "failure_type": rule["failure_type"],
                "signal": rule["signal"],
                "observed_value": value,
                "threshold": rule["threshold"],
                "operator": rule["operator"],
                "unit": rule["unit"],
                "reason": rule["reason"],
            })

    if warnings:
        status = "warning"
    elif missing_signals:
        status = "insufficient_data"
    else:
        status = "healthy"

    return {
        "status": status,
        "prediction_type": "rule_based_baseline",
        "probability": None,
        "probability_note": "No calibrated failure probability is available.",
        "warnings": warnings,
        "missing_signals": missing_signals,
        "observe_only": True,
        "recovery_executed": False,
        "thresholds_calibrated": False,
    }
