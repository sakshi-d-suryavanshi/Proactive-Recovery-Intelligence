from backend.verifier.estimators import estimate_scale_out, estimate_memory, estimate_other
from backend.recovery.snapshot import make_snapshot, verify_snapshot

def test_scale_out_estimator():
    result = estimate_scale_out([0.8, 0.9], 2, 1.0)
    assert abs(result["rho"] - 0.85) < 1e-9
    assert result["violation_likely"] is False

def test_memory_unknown_and_estimate():
    assert estimate_memory(100, 90, 2, 10)["t_hat_seconds"] == 5
    assert estimate_memory(None, 90, 2, 10)["status"] == "unknown"

def test_unsupported_action_unknown():
    assert estimate_other("restart")["status"] == "unknown"

def test_snapshot_integrity():
    snap = make_snapshot("deployment/shop", {"replicas": 3})
    assert verify_snapshot(snap)
    snap["payload"]["replicas"] = 4
    assert not verify_snapshot(snap)
