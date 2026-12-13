from backend.storage.db import Database, utcnow
from backend.evaluation.metrics import evaluate_prediction_events
from experiments.runner import create_episode


def add_pair(db, predicted, occurred, failure_type, episode_id,
             predicted_at, observed_at):
    with db.transaction() as con:
        con.execute(
            """
            INSERT INTO prediction_events
            (episode_id, failure_type, predicted, predicted_at,
             source, evidence_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (episode_id, failure_type, predicted, predicted_at,
             "test_fixture", "{}", utcnow()),
        )
        con.execute(
            """
            INSERT INTO observed_outcomes
            (episode_id, failure_type, occurred, observed_at,
             source, evidence_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (episode_id, failure_type, occurred, observed_at,
             "test_fixture", "{}", utcnow()),
        )


def test_evaluation_calculates_confusion_matrix_and_metrics(tmp_path):
    db = Database(str(tmp_path / "evaluation.db"))

    cases = [
        ("high_cpu", 1, 1),
        ("high_memory", 1, 0),
        ("pod_failure", 0, 1),
        ("network_failure", 0, 0),
    ]

    for failure_type, predicted, occurred in cases:
        episode = create_episode(
            db, "F1", "steady", 42
        )
        add_pair(
            db, predicted, occurred, failure_type,
            episode["episode_id"],
            "2026-12-13T10:00:00+00:00",
            "2026-12-13T10:00:30+00:00",
        )

    result = evaluate_prediction_events(db)

    assert result["status"] == "ok"
    assert result["matched_pairs"] == 4
    assert result["confusion_matrix"] == {
        "tp": 1, "fp": 1, "fn": 1, "tn": 1
    }
    assert result["metrics"]["precision"] == 0.5
    assert result["metrics"]["recall"] == 0.5
    assert result["metrics"]["false_positive_rate"] == 0.5
    assert result["metrics"]["mean_detection_delay_seconds"] == 30.0


def test_evaluation_returns_insufficient_data_when_empty(tmp_path):
    db = Database(str(tmp_path / "empty-evaluation.db"))

    result = evaluate_prediction_events(db)

    assert result["status"] == "insufficient_data"
    assert result["matched_pairs"] == 0
    assert result["metrics"]["precision"] is None
    assert result["metrics"]["recall"] is None


def test_unmatched_records_are_excluded(tmp_path):
    db = Database(str(tmp_path / "unmatched-evaluation.db"))
    episode = create_episode(db, "F1", "steady", 42)

    with db.transaction() as con:
        con.execute(
            """
            INSERT INTO prediction_events
            (episode_id, failure_type, predicted, predicted_at,
             source, evidence_json, created_at)
            VALUES (?, ?, 1, ?, ?, ?, ?)
            """,
            (episode["episode_id"], "high_cpu",
             "2026-12-13T10:00:00+00:00",
             "test_fixture", "{}", utcnow()),
        )

    result = evaluate_prediction_events(db)

    assert result["status"] == "insufficient_data"
    assert result["matched_pairs"] == 0
    assert result["unmatched_predictions"] == 1
    assert result["unmatched_outcomes"] == 0


def test_evaluation_api_returns_insufficient_data(tmp_path):
    from backend.api.app import create_app

    db = Database(str(tmp_path / "evaluation-api.db"))
    client = create_app(db).test_client()

    response = client.get("/api/research/evaluation")

    assert response.status_code == 200
    assert response.json["status"] == "insufficient_data"
    assert response.json["matched_pairs"] == 0
    assert response.json["metrics"]["precision"] is None
