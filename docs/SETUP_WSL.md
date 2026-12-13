# Beginner setup: existing WSL2 + kind environment

Open Ubuntu (WSL) and run one command at a time. Do not recreate or delete your existing cluster.

1. `cd /mnt/c/Users/admin/Desktop`
2. `unzip Proactive_Recovery_Verification_Complete_Project.zip`
3. `cd proactive-recovery-project`
4. `pwd`
5. `python3 --version` (must be 3.12+)
6. `docker version`
7. `kubectl config current-context` (must show `kind-proactive-recovery`)
8. `kubectl get nodes` (expect the existing 3 nodes)
9. `helm version`
10. `cp .env.example .env`
11. `python3 -m venv .venv && source .venv/bin/activate`
12. `python -m pip install --upgrade pip`
13. `pip install -e '.[test]'`
14. `python scripts/init_db.py`
15. `pytest -q`
16. `python -m flask --app backend.api.app:create_app run --host 127.0.0.1 --port 5000` (Terminal 1; for Flask CLI factory use `--app 'backend.api.app:create_app()'` if required by Flask version)
17. New terminal: activate venv, `cd /mnt/c/Users/admin/Desktop/proactive-recovery-project`, then `streamlit run frontend/dashboard.py`
18. Browser: `http://localhost:8501`; API health: `http://127.0.0.1:5000/api/health`.

Run a harmless manifest-only episode: `python -m experiments.runner --scenario F1 --workload steady --seed 42`. It records a plan only; it does not inject a fault.

Preflight: `bash scripts/preflight.sh`. Prometheus port-forward (after installing chart): `kubectl -n monitoring port-forward svc/prometheus-operated 9090:9090`. Confirm actual service name with `kubectl -n monitoring get svc`.

Stop Flask/Streamlit with Ctrl+C. Cleanup the dedicated namespace only after reviewing contents: `kubectl get all -n proactive-recovery-lab`; then `kubectl delete namespace proactive-recovery-lab` only if you intentionally want to remove that namespace. Do not delete the existing kind cluster.
