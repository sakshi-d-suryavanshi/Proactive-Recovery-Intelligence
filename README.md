# Proactive Recovery Verification

A research implementation foundation for **Verifying Proactive Recovery in Kubernetes: Detecting Unnecessary, Ineffective and Harmful Recovery Actions**. The supplied proposal is the research source of truth.

## Safety first
This build defaults to observe-only and a global kill switch. It does not automatically mutate Kubernetes. The verifier, feature extraction, estimator primitives, selector, SQLite schema, Flask API, Streamlit console, experiment manifest runner and safety tests are implemented. A complete live Kubernetes controller/action executor, Chaos Mesh execution and full 120-episode campaign still require cluster-side implementation/validation; see `IMPLEMENTATION_STATUS.md`.

## Quick start
See `START_HERE.md` for the exact WSL steps. Install with `pip install -e '.[test]'`, initialize `python scripts/init_db.py`, run `pytest -q`, start Flask and Streamlit in separate terminals.

## No fabricated results
No trained model, L0 baseline, benchmark score, labelled research dataset or completed episode is bundled. Test-only synthetic fixtures are not used as research evidence.
