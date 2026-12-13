# START HERE

1. Extract this ZIP to `/mnt/c/Users/admin/Desktop/proactive-recovery-project` from WSL.
2. Open WSL Ubuntu and run `cd /mnt/c/Users/admin/Desktop/proactive-recovery-project`.
3. Check existing cluster only: `kubectl config current-context` and `kubectl get nodes`. Do not recreate it.
4. Run `bash scripts/preflight.sh`; it must confirm context `kind-proactive-recovery`.
5. Create environment: `cp .env.example .env && python3 -m venv .venv && source .venv/bin/activate`.
6. Install: `pip install -e '.[test]'`.
7. Initialize database: `python scripts/init_db.py`.
8. Test: `pytest -q`.
9. Terminal 1: `flask --app 'backend.api.app:create_app()' run --host 127.0.0.1 --port 5000`.
10. Terminal 2: activate the same venv and run `streamlit run frontend/dashboard.py`.
11. Open `http://localhost:8501`.
12. Harmless manifest-only test: `python -m experiments.runner --scenario F1 --workload steady --seed 42`.

**Do not enable live actions or run Chaos Mesh experiments yet.** Read `docs/SAFETY.md` and `IMPLEMENTATION_STATUS.md` first.
