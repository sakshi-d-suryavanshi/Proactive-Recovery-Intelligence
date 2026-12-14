import json

from backend.api.app import create_app
from backend.storage.db import Database
from backend.recovery.snapshot import make_snapshot


def make_test_action(db, action_id="test-action-1", snapshot_target=None):
    target = "deployment/test-shop"
    snapshot_target = snapshot_target or target
    snapshot = make_snapshot(snapshot_target, {"replicas": 3})
    snapshot_id = "test-snapshot-1"

    with db.transaction() as con:
        con.execute(
            """INSERT INTO snapshots
            (id, target, payload_json, sha256, valid, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                snapshot_id,
                snapshot_target,
                json.dumps(snapshot["payload"]),
                snapshot["sha256"],
                1,
                snapshot["created_at"],
            ),
        )
        con.execute(
            """INSERT INTO actions
            (id, episode_id, target, failure_type, action_type, status,
             idempotency_key, snapshot_id, details_json, created_at)
            VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                action_id,
                target,
                "cpu",
                "scale_out",
                "completed",
                "test-key-" + action_id,
                snapshot_id,
                "{}",
                snapshot["created_at"],
            ),
        )
    return action_id


def test_recovery_verification_saves_verdict(tmp_path):
    db = Database(str(tmp_path / "verify.db"))
    action_id = make_test_action(db)
    client = create_app(db).test_client()

    response = client.post(
        f"/api/actions/{action_id}/verify",
        json={
            "l0_ms": 100,
            "stability_samples": [
                {"p95_ms": 80, "error_rate": 0.001},
                {"p95_ms": 90, "error_rate": 0.002},
            ],
            "slo_before": 5,
            "slo_after": 1,
            "no_action_violation": True,
            "new_failures": False,
        },
    )

    assert response.status_code == 201
    assert response.json["verdict"] == "effective"
    assert response.json["snapshot_verified"] is True
    assert response.json["recovery_executed"] is False
    assert response.json["rollback_executed"] is False

    history = client.get("/api/recovery/verifications")
    assert history.status_code == 200
    assert history.json["count"] == 1
    assert history.json["verifications"][0]["action_id"] == action_id


def test_missing_action_is_rejected(tmp_path):
    db = Database(str(tmp_path / "missing.db"))
    client = create_app(db).test_client()

    response = client.post(
        "/api/actions/does-not-exist/verify",
        json={
            "l0_ms": 100,
            "stability_samples": [],
            "slo_before": 1,
            "slo_after": 1,
            "no_action_violation": None,
        },
    )

    assert response.status_code == 404


def test_invalid_evidence_is_rejected(tmp_path):
    db = Database(str(tmp_path / "invalid.db"))
    action_id = make_test_action(db)
    client = create_app(db).test_client()

    response = client.post(
        f"/api/actions/{action_id}/verify",
        json={
            "l0_ms": -10,
            "stability_samples": [],
            "slo_before": 1,
            "slo_after": 1,
            "no_action_violation": False,
        },
    )

    assert response.status_code == 400


def test_missing_counterfactual_remains_ambiguous(tmp_path):
    db = Database(str(tmp_path / "ambiguous.db"))
    action_id = make_test_action(db)
    client = create_app(db).test_client()

    response = client.post(
        f"/api/actions/{action_id}/verify",
        json={
            "l0_ms": 100,
            "stability_samples": [],
            "slo_before": None,
            "slo_after": None,
            "no_action_violation": None,
        },
    )

    assert response.status_code == 201
    assert response.json["verdict"] == "ambiguous"



def test_snapshot_target_mismatch_is_rejected(tmp_path):
    db = Database(str(tmp_path / "mismatch.db"))
    action_id = make_test_action(
        db,
        snapshot_target="deployment/different-shop",
    )
    client = create_app(db).test_client()

    response = client.post(
        f"/api/actions/{action_id}/verify",
        json={
            "l0_ms": 100,
            "stability_samples": [
                {"p95_ms": 80, "error_rate": 0.001},
            ],
            "slo_before": 5,
            "slo_after": 1,
            "no_action_violation": True,
            "new_failures": False,
        },
    )

    assert response.status_code == 409
    assert "Snapshot integrity check failed" in response.json["error"]

    history = client.get("/api/recovery/verifications")
    assert history.status_code == 200
    assert history.json["count"] == 0



def test_observation_only_episode_cannot_receive_verdict(tmp_path):
    db = Database(str(tmp_path / "observation-only.db"))
    action_id = make_test_action(db)

    with db.transaction() as con:
        con.execute(
            """INSERT INTO episodes
            (id, pair_id, scenario, workload, seed, mode, status,
             manifest_json, created_at)
            VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "observation-episode-1",
                "OBSERVATION_ONLY",
                "steady",
                0,
                "observe",
                "observing",
                "{}",
                "2026-12-14T00:00:00+00:00",
            ),
        )
        con.execute(
            "UPDATE actions SET episode_id=? WHERE id=?",
            ("observation-episode-1", action_id),
        )

    client = create_app(db).test_client()
    response = client.post(
        f"/api/actions/{action_id}/verify",
        json={
            "l0_ms": 100,
            "stability_samples": [
                {"p95_ms": 80, "error_rate": 0.001},
            ],
            "slo_before": 5,
            "slo_after": 1,
            "no_action_violation": True,
            "new_failures": False,
        },
    )

    assert response.status_code == 409
    assert "Observation-only" in response.json["error"]

    history = client.get("/api/recovery/verifications")
    assert history.status_code == 200
    assert history.json["count"] == 0
