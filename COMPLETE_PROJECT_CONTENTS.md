# Complete project contents

- `backend/`: Flask API, config, controller state machine, telemetry, predictors, recovery safety/snapshot, verifier, selector, SQLite persistence.
- `frontend/dashboard.py`: Streamlit operator dashboard.
- `experiments/`: scenario library and deterministic manifest runner.
- `analysis/`: paired-run statistics and CSV summaries.
- `kubernetes/`: dedicated namespace, least-privilege observer RBAC, Prometheus values, Online Boutique/Chaos Mesh guidance.
- `scripts/`: preflight, database initialization and backup.
- `tests/`: verifier, selector, safety, feature and API tests.
- `docs/`: architecture, method, setup, safety, API and troubleshooting.
- Root metadata: pyproject, requirements, env template, README, traceability, status, start guide.
