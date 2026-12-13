# API
- `GET /api/health` service health.
- `GET /api/status` configured context and safety mode.
- `GET /api/actions` latest action audit entries.
- `GET /api/bandit/<failure_type>` persisted Q values.
- `POST /api/experiments/validate` validates scenario/workload/seed payload.
All mutation routes are intentionally absent until live execution adapters, confirmations and integration tests are complete. Errors use JSON.
