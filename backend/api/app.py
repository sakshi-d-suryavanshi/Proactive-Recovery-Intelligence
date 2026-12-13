"""Flask API for proactive recovery verification."""
from flask import Flask, jsonify, request
import json
import uuid

from backend.config import settings
from backend.storage.db import Database, utcnow
from backend.telemetry.prometheus import PrometheusClient
from backend.predictor.rules import evaluate_rules
from backend.evaluation.metrics import evaluate_prediction_events


def create_app(db=None):
    app = Flask(__name__)
    database = db or Database(settings.database_path)

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "service": "proactive-recovery-api"
        })

    @app.get("/api/status")
    def status():
        return jsonify({
            "controller": "not_started_by_api",
            "observe_only": settings.observe_only,
            "kill_switch": settings.kill_switch,
            "namespace": settings.namespace,
            "context": settings.kube_context
        })

    @app.get("/api/telemetry")
    def telemetry():
        try:
            client = PrometheusClient(settings.prometheus_url)
            snapshot = client.research_snapshot(settings.namespace)
            return jsonify(snapshot)

        except Exception as exc:
            app.logger.exception("Prometheus telemetry request failed")
            return jsonify({
                "status": "error",
                "source": "prometheus",
                "message": str(exc)
            }), 502

    @app.get("/api/research/features")
    def research_features():
        try:
            window = int(request.args.get("window_seconds", "300"))
            step = int(request.args.get("step_seconds", "15"))

            if not 60 <= window <= 3600:
                return jsonify({
                    "error": "window_seconds must be between 60 and 3600"
                }), 400

            if not 5 <= step <= 60:
                return jsonify({
                    "error": "step_seconds must be between 5 and 60"
                }), 400

            import time
            end = time.time()
            start = end - window

            client = PrometheusClient(settings.prometheus_url)
            result = client.research_features(
                settings.namespace, start, end, step
            )
            return jsonify(result)

        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            app.logger.exception("Historical research query failed")
            return jsonify({
                "status": "error",
                "source": "prometheus",
                "message": str(exc)
            }), 502

    @app.get("/api/research/timeseries")
    def research_timeseries():
        try:
            window = int(request.args.get("window_seconds", "300"))
            step = int(request.args.get("step_seconds", "15"))

            if not 60 <= window <= 3600:
                return jsonify({
                    "error": "window_seconds must be between 60 and 3600"
                }), 400

            if not 5 <= step <= 60:
                return jsonify({
                    "error": "step_seconds must be between 5 and 60"
                }), 400

            import time
            end = time.time()
            start = end - window

            client = PrometheusClient(settings.prometheus_url)
            result = client.research_timeseries(
                settings.namespace, start, end, step
            )
            return jsonify(result)

        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            app.logger.exception("Historical time-series query failed")
            return jsonify({
                "status": "error",
                "source": "prometheus",
                "message": str(exc)
            }), 502

    @app.get("/api/research/predict")
    def research_predict():
        try:
            window = int(request.args.get("window_seconds", "300"))
            step = int(request.args.get("step_seconds", "15"))

            if not 60 <= window <= 3600:
                return jsonify({
                    "error": "window_seconds must be between 60 and 3600"
                }), 400

            if not 5 <= step <= 60:
                return jsonify({
                    "error": "step_seconds must be between 5 and 60"
                }), 400

            import time
            end = time.time()
            start = end - window

            client = PrometheusClient(settings.prometheus_url)
            telemetry = client.research_features(
                settings.namespace, start, end, step
            )

            prediction = evaluate_rules(telemetry["features"])

            return jsonify({
                "source": telemetry["source"],
                "namespace": telemetry["namespace"],
                "window_start": telemetry["window_start"],
                "window_end": telemetry["window_end"],
                "sample_counts": telemetry["sample_counts"],
                "features": telemetry["features"],
                "prediction": prediction,
            })

        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            app.logger.exception("Research prediction request failed")
            return jsonify({
                "status": "error",
                "source": "prometheus",
                "message": str(exc)
            }), 502

    @app.get("/api/research/evaluation")
    def research_evaluation():
        try:
            result = evaluate_prediction_events(database)
            return jsonify(result)
        except Exception:
            app.logger.exception("Research evaluation request failed")
            return jsonify({
                "status": "error",
                "message": "Evaluation could not be completed."
            }), 500

    @app.get("/api/actions")
    def actions():
        with database.connect() as connection:
            rows = connection.execute(
                """
                SELECT id, target, action_type, status,
                       created_at, details_json
                FROM actions
                ORDER BY created_at DESC
                LIMIT 100
                """
            ).fetchall()

        return jsonify([dict(row) for row in rows])

    @app.get("/api/bandit/<failure_type>")
    def bandit(failure_type):
        with database.connect() as connection:
            rows = connection.execute(
                "SELECT action_type, q, n FROM bandit WHERE failure_type=?",
                (failure_type,)
            ).fetchall()

        return jsonify([dict(row) for row in rows])

    @app.post("/api/experiments/validate")
    def validate_experiment():
        body = request.get_json(silent=True) or {}
        required = {"scenario", "workload", "seed"}
        missing = required - body.keys()

        if missing:
            return jsonify({
                "error": "validation_error",
                "missing": sorted(missing)
            }), 400

        valid = (
            body["scenario"] in
            ["F1", "F2", "F3", "F4", "F5", "C1", "C2"]
            and body["workload"] in
            ["steady", "ramp", "spike", "wave"]
        )

        return jsonify({
            "valid": valid,
            "observe_only": True
        })


    @app.post("/api/research/observation-sessions")
    def start_observation_session():
        if not settings.observe_only:
            return jsonify({
                "error": "observe_only_required",
                "message": "Observation sessions require observe-only mode."
            }), 409

        session_id = str(uuid.uuid4())
        created_at = utcnow()

        manifest = {
            "episode_id": session_id,
            "scenario": "OBSERVATION_ONLY",
            "workload": "steady",
            "seed": 0,
            "mode": "observe",
            "created_at": created_at,
            "execution": "prometheus_observation_only",
            "note": "Telemetry observation only; no fault injection or recovery."
        }

        try:
            with database.transaction() as connection:
                connection.execute(
                    """
                    INSERT INTO episodes(
                        id, pair_id, scenario, workload, seed,
                        mode, status, manifest_json, created_at
                    )
                    VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        session_id, "OBSERVATION_ONLY", "steady", 0,
                        "observe", "observing",
                        json.dumps(manifest), created_at
                    )
                )

            return jsonify({
                "status": "observing",
                "episode_id": session_id,
                "mode": "observe",
                "execution": "prometheus_observation_only",
                "fault_injection": False,
                "recovery_executed": False
            }), 201

        except Exception:
            app.logger.exception("Could not start observation session")
            return jsonify({
                "error": "observation_session_failed"
            }), 500


    @app.post("/api/research/observation-sessions/<session_id>/samples")
    def collect_observation_sample(session_id):
        if not settings.observe_only:
            return jsonify({
                "error": "observe_only_required"
            }), 409

        with database.connect() as connection:
            episode = connection.execute(
                """
                SELECT id, scenario, mode, status
                FROM episodes WHERE id = ?
                """,
                (session_id,)
            ).fetchone()

        if episode is None:
            return jsonify({"error": "episode_not_found"}), 404

        if (
            episode["scenario"] != "OBSERVATION_ONLY"
            or episode["mode"] != "observe"
            or episode["status"] != "observing"
        ):
            return jsonify({
                "error": "episode_not_observing"
            }), 409

        try:
            client = PrometheusClient(settings.prometheus_url)
            snapshot = client.research_snapshot(settings.namespace)

            if not isinstance(snapshot, dict):
                raise ValueError("Prometheus returned an invalid snapshot.")

            collected_at = snapshot.get("collected_at")
            if not isinstance(collected_at, str) or not collected_at:
                raise ValueError("Snapshot has no collection timestamp.")

            payload_json = json.dumps(
                snapshot, allow_nan=False, separators=(",", ":")
            )
            created_at = utcnow()

            with database.transaction() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO observation_samples(
                        episode_id, collected_at, source,
                        payload_json, created_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        session_id,
                        collected_at,
                        "prometheus",
                        payload_json,
                        created_at
                    )
                )
                sample_id = cursor.lastrowid

            return jsonify({
                "status": "recorded",
                "sample_id": sample_id,
                "episode_id": session_id,
                "collected_at": collected_at,
                "source": "prometheus",
                "predictions_created": False,
                "outcomes_created": False,
                "recovery_executed": False
            }), 201

        except Exception:
            app.logger.exception("Could not collect observation sample")
            return jsonify({
                "error": "observation_sample_failed"
            }), 502


    def validate_evidence_payload(body, label_field, timestamp_field):
        if not isinstance(body, dict):
            return None, "Request body must be a JSON object."

        required = {
            "episode_id", "failure_type", label_field,
            timestamp_field, "source", "evidence"
        }
        missing = required - body.keys()
        if missing:
            return None, "Missing fields: " + ", ".join(sorted(missing))

        if type(body[label_field]) is not int or body[label_field] not in (0, 1):
            return None, label_field + " must be integer 0 or 1."

        for field in ("episode_id", "failure_type", "source"):
            if not isinstance(body[field], str) or not body[field].strip():
                return None, field + " must be a non-empty string."

        if len(body["failure_type"]) > 64 or len(body["source"]) > 200:
            return None, "failure_type or source is too long."

        timestamp = body[timestamp_field]
        if not isinstance(timestamp, str):
            return None, timestamp_field + " must be an ISO-8601 string."

        try:
            from datetime import datetime
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                raise ValueError("Timezone offset is required.")
        except (ValueError, TypeError):
            return None, timestamp_field + " must include a valid timezone."

        evidence = body["evidence"]
        if not isinstance(evidence, dict) or not evidence:
            return None, "evidence must be a non-empty JSON object."

        try:
            evidence_json = json.dumps(evidence, allow_nan=False)
        except (TypeError, ValueError):
            return None, "evidence must contain valid JSON values."

        return {
            "episode_id": body["episode_id"].strip(),
            "failure_type": body["failure_type"].strip(),
            "label": body[label_field],
            "timestamp": timestamp,
            "source": body["source"].strip(),
            "evidence_json": evidence_json,
        }, None

    @app.post("/api/research/predictions")
    def record_research_prediction():
        body = request.get_json(silent=True)
        data, error = validate_evidence_payload(
            body, "predicted", "predicted_at"
        )
        if error:
            return jsonify({"error": "validation_error", "message": error}), 400

        try:
            with database.transaction() as connection:
                episode = connection.execute(
                    "SELECT status FROM episodes WHERE id=?",
                    (data["episode_id"],)
                ).fetchone()

                if episode is None:
                    return jsonify({"error": "episode_not_found"}), 404
                if episode["status"] != "observing":
                    return jsonify({
                        "error": "episode_not_observing",
                        "message": "Evidence can only be recorded for an observing episode."
                    }), 409

                connection.execute(
                    """
                    INSERT INTO prediction_events(
                        episode_id, failure_type, predicted, predicted_at,
                        source, evidence_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data["episode_id"], data["failure_type"],
                        data["label"], data["timestamp"], data["source"],
                        data["evidence_json"], utcnow()
                    )
                )

            return jsonify({"status": "recorded", "record_type": "prediction"}), 201

        except Exception as exc:
            if "UNIQUE constraint failed" in str(exc):
                return jsonify({"error": "duplicate_record"}), 409
            app.logger.exception("Could not record research prediction")
            return jsonify({"error": "prediction_record_failed"}), 500

    @app.post("/api/research/outcomes")
    def record_research_outcome():
        body = request.get_json(silent=True)
        data, error = validate_evidence_payload(
            body, "occurred", "observed_at"
        )
        if error:
            return jsonify({"error": "validation_error", "message": error}), 400

        try:
            with database.transaction() as connection:
                episode = connection.execute(
                    "SELECT status FROM episodes WHERE id=?",
                    (data["episode_id"],)
                ).fetchone()

                if episode is None:
                    return jsonify({"error": "episode_not_found"}), 404
                if episode["status"] != "observing":
                    return jsonify({
                        "error": "episode_not_observing",
                        "message": "Evidence can only be recorded for an observing episode."
                    }), 409

                connection.execute(
                    """
                    INSERT INTO observed_outcomes(
                        episode_id, failure_type, occurred, observed_at,
                        source, evidence_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data["episode_id"], data["failure_type"],
                        data["label"], data["timestamp"], data["source"],
                        data["evidence_json"], utcnow()
                    )
                )

            return jsonify({"status": "recorded", "record_type": "outcome"}), 201

        except Exception as exc:
            if "UNIQUE constraint failed" in str(exc):
                return jsonify({"error": "duplicate_record"}), 409
            app.logger.exception("Could not record research outcome")
            return jsonify({"error": "outcome_record_failed"}), 500

    return app
