# Platform health, readiness, and metrics

## Endpoints

- `GET /health` - liveness. Returns `200` with `status`, `service`, and
  `version`. It does not probe dependencies.
- `GET /ready` - readiness. Returns `200` with `{"status":"ready","checks":{...}}`
  when required dependencies are reachable. Returns `503` with a structured
  error payload (`error.code = "not_ready"`) when a required dependency is not
  ready.
- `GET /metrics` - Prometheus text format (`text/plain; version=0.0.4`).
  Exposes lightweight inventory/deployment/alert gauges (`linsec_hosts_total`,
  `linsec_deployments_total`, `linsec_alerts_total`). The endpoint is
  unauthenticated like `/health` and `/ready`; expose it only on trusted
  networks or behind the reverse proxy.

## Readiness scope

- **Database**: always checked (`SELECT 1`). A database failure makes the
  instance not ready.
- **Redis / RQ queue**: checked only when `LINSEC_REDIS_URL` is configured.
  A non-empty `LINSEC_REDIS_URL` selects the RQ deployment queue
  (`backend.queue.RqJobQueue`), so Redis becomes a required readiness
  dependency. When `LINSEC_REDIS_URL` is empty, LinSec uses the in-process
  thread queue and Redis is not checked.

The implementation lives in `backend/api/health.py` (single source of truth for
these routes).
