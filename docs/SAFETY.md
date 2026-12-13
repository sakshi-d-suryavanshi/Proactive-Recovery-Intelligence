# Safety model
- Default `OBSERVE_ONLY=true` and `GLOBAL_KILL_SWITCH=true`.
- Exact context allowlist: `kind-proactive-recovery`; preflight refuses any other context.
- Dedicated namespace: `proactive-recovery-lab`.
- Never target production. No arbitrary shell endpoint exists.
- Node operations disabled by default; drain requires explicit enablement and manual confirmation, and must respect PDBs/system namespaces.
- Maximum three actions per target in a rolling 30-minute window; fourth is blocked. Cooldown, timeout, retries, idempotency and distributed locking must be wired into any live executor before enabling it.
- Snapshots cover Kubernetes object specs only, not PV contents, external databases or irreversible side effects. Never automatically delete persistent volumes.
- Harmful action: rollback only from verified snapshot; rollback failure is critical and must stop subsequent actions.
