# ADR-001: Automatic recovery policy for failed post-run evidence or ingest steps

- Status: Proposed
- Date: 2026-12-14
- Deciders: Architect, Product Owner, Dev, QA
- Related: TASK-12, TASK-19, FR-202, NFR-2, NFR-3, D-004; incident `livepatch-check` job `d2cf93af` (Debian)

## Context

On 14 Dec a `livepatch-check` run on Debian (job `d2cf93af`) failed at the evidence-ingest URI task. The
payload rendered `exposure_days: ""`, the ingest API correctly answered `422`, and `no_log: true` hid the
cause. A read-only check therefore looked like a failed deployment, and the operator could neither see why
nor judge whether it mattered.

Evidence steps run *after* the real work: they persist what happened (livepatch state, OpenSCAP ARF, patch
results) so KPIs and history stay complete. Their failure says nothing about the security state of the
targets, but it does degrade observability. TASK-12 already improved `livepatch-check` (typed payload with
`null` instead of `""`, 3 retries, `failed_when: false`, visible warning). This ADR decides how far that
pattern generalizes and what the platform does at deployment level.

### Current failure paths

| Path | Examples | Today |
|---|---|---|
| Ingest POST | livepatch, OpenSCAP scan/verify/remediate, patch results | livepatch is best-effort (TASK-12: 3 retries, warn); the others are fatal tasks |
| Evidence upload / artifact fetch | OpenSCAP ARF fetch, hardening report fetch | fatal; evidence is lost if the fetch fails |
| Log shipping | worker writes Ansible output to `log_path` | no remote sink, no retry; a lost log is silently lost |

## Decision

Adopt a **two-layer policy**: the playbook owns the evidence step, the worker owns the job verdict.

### Layer 1 - playbook (evidence producer)

1. Build the payload typed and validate it before sending (unknown numbers are `null`, never `""` or `0` - D-004).
2. Retry only *retryable* errors, bounded (3 attempts, backoff), and only when the POST is idempotent.
3. Never retry *permanent* errors: a `422` is a payload bug, not a transient condition.
4. Always best-effort (`failed_when: false`) **plus** a visible warning - never silent.
5. Skip ingest in check mode: a dry run must not record evidence.
6. Keep `no_log: true` on the request, but emit a sanitized diagnostic (host, step, HTTP status, short
   reason; never headers or token).

### Layer 2 - worker / deployment

1. **No automatic retry of the whole deployment once targets have run.** Re-running would replay
   remediation (package installs, restarts, reboots), can mask a real failure and duplicates evidence.
   Whole-job retry stays operator-triggered (existing `/retry` endpoint); it may be automatic only for
   *pre-execution* failures (preflight, queue).
2. Turn evidence warnings into structured `DeploymentEvent(level="warning")` records (host, step, status).
3. Keep the persisted terminal status `succeeded` when the main run succeeded; the API/UI derives a
   display state **`succeeded_with_warnings`**. Do not add a persisted enum value now: FR-202 statuses are
   consumed by filters, SSE and tests.
4. A real deployment failure is never downgraded to a warning.

### Failure classification

| Class | Examples | Behavior |
|---|---|---|
| Retryable | timeout, connection reset/refused, `429`, `502/503/504` | bounded retry, then warn |
| Permanent | `400/401/403/404/409/422` | no retry, warn; action = fix payload, credentials, permissions or onboard the host |
| Non-fatal after success | ingest POST, optional artifact upload, log shipping | warn, job stays `succeeded_with_warnings` |
| Always fatal | unreachable host, failed remediation/scan, missing source report, preflight (SSH key), main-run timeout | job `failed`, never hidden |

### Data integrity

- Never send partial or unvalidated evidence; a failed step leaves the KPI **unknown/stale**, never zero.
- Retrying a POST is only safe once ingest is **idempotent**. `livepatch` ingest currently appends a row
  per POST, so a timeout-then-retry duplicates evidence. Require an idempotency key (deployment id + host +
  step + payload hash) or an upsert on the natural key.
- Without an idempotency key, retry only pre-send failures; with one, `5xx`/timeouts are retryable too.

### Surfacing

- Job log: one explicit `WARNING:` line, never a secret.
- Deployment detail: warning events listed, badge on `succeeded_with_warnings`.
- API: warnings exposed in the deployment payload (events or a `warnings` field).
- Observability: counter `linsec_evidence_ingest_failures_total{step,reason}` and a count of deployments
  with warnings; each warning is also audited (NFR-3).

## Options considered

- **A. Keep evidence steps fatal (pre-TASK-12).** Rejected: a monitoring detail masks the real result; the
  operator cannot tell evidence failure from security failure.
- **B. Automatically retry the whole deployment.** Rejected for post-run failures: replays side effects,
  can mask a real failure, duplicates evidence, may reboot hosts. Only acceptable before execution.
- **C. Playbook best-effort only (generalize TASK-12).** Insufficient: the warning exists only in the log,
  no structured status or KPI, the permanent `422` is retried, no idempotency.
- **D. Two layers + classification + structured warning + no whole-job retry + idempotent ingest.
  (Recommended)**
- **E. Durable evidence outbox.** The playbook writes evidence to a controller-side outbox and a worker
  ingests it with retries independently of the deployment. More robust but heavier; deferred until failure
  rates justify it.

## Consequences

- Positive: a successful run is reported as successful; evidence gaps become visible, measurable and
  actionable; permanent errors stop wasting retries; no duplicate evidence; real failures stay fatal.
- Negative: `succeeded_with_warnings` is a derived state (UI and API must agree on the rule); ingest
  endpoints need idempotency work; more warning events to store and prune.
- Follow-up stories: TASK-34 (worker warning events + derived status in API/UI);
  TASK-35 (generalize the pattern to OpenSCAP and patch ingest tasks with 4xx non-retryable);
  TASK-36 (idempotency keys/dedupe on ingest endpoints); TASK-37 (metrics counters and
  unknown-on-failure KPI); TASK-38 (evaluate the evidence outbox).
