# GoModel

**Image:** `enterpilot/gomodel@sha256:4ba44c41…` (GoModel v0.2.9), a single Go
binary on a distroless nonroot base with an embedded dashboard. No external
database is required: config, auth keys and request logs live in a SQLite file
under `/app/data` (a named volume, recreated with the container on every fresh
repetition).

**Setup:** `config/config.yaml` points one OpenAI-compatible provider at the
rig's fake LLM and allowlists the nine rig model names, so a bare `model` in the
request body resolves and is forwarded unchanged. `GOMODEL_OFFLINE=true` keeps
startup hermetic (no update check, no remote model-catalog download). Managed
keys are minted with `POST /admin/auth-keys` using `GOMODEL_MASTER_KEY`; the
rig sets the master key, so inbound auth is real.

**Controls available in this build:** managed API keys, user-path scoping,
rate limits, budgets, guardrails, virtual models/aliases, response caching,
Prometheus metrics, and a request log. **None of the optional governance
controls is enabled for the measured scenarios** — a relay run measures the
relay, not a policy. Request logging and usage tracking stay on because they
are the gateway's default and the other targets are measured with them on.

**Overhead:** this build exposes Prometheus metrics (`/metrics`, enabled with
`METRICS_ENABLED=true`) but no per-response timing header, so the
gateway-overhead columns stay empty. Compare end-to-end rate and latency only.
`TARGET_METRICS_PATH=/metrics` snapshots the gateway's own metrics before and
after each repetition.

**Prompt retention:** enabled. `logging.enabled: true`, `log_bodies: true` and
`log_headers: true` store each request and response body in `request_logs.data`
under `/app/data`, with `logging.retention_days: 30`. Verified: a probe prompt
and its answer appear verbatim in the request log. The log store is inside the
gateway container, so its write cost is part of the measured relay.

**Anthropic Messages:** GoModel serves `/v1/messages` natively and translates it
to the configured OpenAI provider (the response is an Anthropic-shaped
`message`). `08-messages-nonstream` measures that translation path, a separate
result from the OpenAI chat scenario.

**Deviations:** none beyond the logging/usage defaults above; the 512 MiB
profile cap fit, so no `GOMODEL_MEM` override was needed.
