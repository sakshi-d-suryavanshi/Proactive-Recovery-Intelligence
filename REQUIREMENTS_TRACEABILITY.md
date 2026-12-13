# Requirements traceability

| Proposal requirement | Implementation | Tests / status |
|---|---|---|
| Four-module M1–M4 architecture | `backend/telemetry`, `predictor`, `recovery`/`selector`, `verifier`; `docs/ARCHITECTURE.md` | Partial integration; live controller not wired |
| 15s telemetry / 5m features | `backend/predictor/features.py`, config | Feature unit tests; scheduler integration pending |
| Threshold, trend, HistGradientBoosting | `backend/predictor/models.py` | Training utility; episode split/evaluation pipeline pending |
| SLO every sample, 2×L0, 1% errors | `backend/verifier/engine.py` | `tests/test_verifier.py`; measured L0 required |
| Scale-out and memory counterfactual | `backend/verifier/estimators.py` | Implemented heuristic functions; estimator test expansion needed |
| Unknown for unsupported estimators | `backend/verifier/estimators.py` | Explicit unknown response |
| Four verdicts, harmful priority | `backend/verifier/engine.py` | `tests/test_verifier.py` |
| Epsilon-greedy, rewards, Q persistence | `backend/selector/bandit.py`, `backend/storage/db.py` | `tests/test_selector.py`; replay endpoint pending |
| F1–F5, C1–C2 and four workloads | `experiments/scenarios.yaml`, `runner.py` | Manifest validation; fault executors pending |
| Locust shapes / Chaos Mesh | `experiments/`, `kubernetes/chaos-mesh/` | Templates/guidance only; execution pending |
| Safe kind context and namespace | `scripts/preflight.sh`, `backend/recovery/safety.py`, `kubernetes/namespace.yaml` | `tests/test_safety.py` |
| Seven Kubernetes actions + snapshots/rollback | `backend/recovery/snapshot.py` | Snapshot hashing; action adapters/restore pending |
| 3 actions / 30 min | `backend/recovery/safety.py` | Fourth-action test |
| Node drain confirmation/PDB guard | `docs/SAFETY.md`, `.env.example` | Not implemented as executor; disabled by default |
| Non-blocking stability state | `backend/controller/state_machine.py` | Primitive implemented; controller loop integration pending |
| B0–B2 and full method paired evaluation | `analysis/evaluate.py`, experiment manifests | Paired runner and baseline adapters pending |
| Wilcoxon paired statistics | `analysis/evaluate.py` | Function implemented; needs measured paired CSV |
| Flask endpoints | `backend/api/app.py` | `tests/test_api.py` |
| Streamlit dashboard panels | `frontend/dashboard.py` | Smoke test pending in target environment |
| SQLite entities, UTC, FK, indexes | `backend/storage/db.py` | API and selector tests exercise DB |
| CSV export / plots | `analysis/evaluate.py` | Summary CSV helper; plots pending |
| Beginner WSL guide | `docs/SETUP_WSL.md`, `START_HERE.md` | Documentation |
| 120 labelled episodes / 10 manual validation | runner and scenario definitions | Not run; no dataset fabricated |
| 30-minute fault-free L0 baseline | research method docs | Must be measured by user |

## Action matrix
| Action | Current state |
|---|---|
| Scale out | Policy concept only; live adapter pending |
| Raise CPU limit | Live adapter pending |
| Raise memory limit | Live adapter pending |
| Restart workload/pods | Live adapter pending |
| Rollout undo | Live adapter pending |
| Cordon node | Disabled; live adapter pending |
| Drain node | Disabled; explicit enable/confirmation/PDB implementation pending |
