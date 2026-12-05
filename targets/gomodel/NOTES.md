# GoModel

**Image:** `enterpilot/gomodel@sha256:4ba44c41…` (GoModel v0.2.9), a single Go
binary on a distroless nonroot base with an embedded dashboard. No external
database is required: config, auth keys and request logs live in a SQLite file
under `/app/data` (a named volume, recreated with the container on every fresh
repetition).

**Setup:** `config/config.yaml` points one OpenAI-compatible provider at the
rig's fake LLM and allowlists the six rig model names, so a bare `model` in the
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

**Tiers (`--mode relay|governance`):**
- **`governance` (default):** backed by the rig's Postgres (`STORAGE_TYPE=postgresql`),
  with request metadata logging and token usage tracking on (`LOGGING_ENABLED=true`,
  `USAGE_ENABLED=true`) and **prompt/response body and header logging disabled**
  (`LOGGING_LOG_BODIES=false`, `LOGGING_LOG_HEADERS=false`) for parity with the
  other governance targets.
- **`relay`:** SQLite auth keys only, with request logging and usage tracking
  disabled (`LOGGING_ENABLED=false`, `USAGE_ENABLED=false`) so zero DB rows are
  written on the request path.

**Anthropic Messages:** GoModel serves `/v1/messages` natively and translates it
to the configured OpenAI provider (the response is an Anthropic-shaped
`message`). `08-messages-nonstream` (extended) measures that translation path.

**Deviations:** `log_bodies` and `log_headers` are disabled (GoModel defaults
them on) so GoModel is not penalized for storing full prompt payloads when no
other target does. The 512 MiB profile cap fit, so no `GOMODEL_MEM` override
was needed.
