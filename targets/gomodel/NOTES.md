# GoModel

**Image:** `enterpilot/gomodel@sha256:c9117cf5…` (GoModel v0.2.14), a single Go
binary on a distroless nonroot base with an embedded dashboard. In `governance`
mode (default) it connects to the rig's Postgres (`STORAGE_TYPE=postgresql`); in
`relay` mode it uses a local SQLite file under `/app/data` (a named volume,
recreated on every fresh repetition) for auth keys only with zero per-request DB
writes.

**Setup:** `config/config.yaml` points one OpenAI-compatible provider at the
rig's fake LLM and allowlists all nine rig model names, so a bare `model` in the
request body resolves and is forwarded unchanged. `GOMODEL_OFFLINE=true` keeps
startup hermetic (no update check, no remote model-catalog download). Managed
keys are minted with `POST /admin/auth-keys` using `GOMODEL_MASTER_KEY`; the
rig sets the master key, so inbound auth is real.

**Controls available in this build:** managed API keys, user-path scoping,
rate limits, budgets, guardrails, virtual models/aliases, response caching,
Prometheus metrics, and a request log. **None of the optional policy controls
(budgets, rate limits, guardrails) is enabled for the core scenarios.** Request
metadata logging and token usage tracking are controlled by `--mode` (see Tiers
below).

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
