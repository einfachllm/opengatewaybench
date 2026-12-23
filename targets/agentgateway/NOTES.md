# agentgateway

**Image:** `cr.agentgateway.dev/agentgateway@sha256:d6298255…` (v1.8.1), a
single Rust process. Solo.io's open-source data plane; the same binary is used
in Kubernetes standalone and Gateway API deployments.

**Setup:** `config.yaml` (relay) and `config-governance.yaml` (governance)
declare one catch-all model with a `custom` provider pointed at
`fake-llm:9000/v1`, declaring the `completions`, `messages` and `responses`
formats. agentgateway translates between the client's dialect and the format the
upstream accepts, so the same entry answers OpenAI Chat Completions, Anthropic
Messages and OpenAI Responses, streamed and non-streamed. A `directResponse`
route on `/health` gives run.sh a readiness probe (agentgateway otherwise
answers 400 for unknown paths).

**Relay vs governance:** the tier is the presence of `config.database`.
- **Relay** (`config.yaml`): no database, access log off (`RUST_LOG=warn`), zero rows
  written per request.
- **Governance** (`config-governance.yaml`): `config.database` points at the
  rig's Postgres; agentgateway migrates the `request_logs` schema on boot and
  writes one row per LLM request (`input_tokens`, `output_tokens`,
  `total_tokens`, `cost`, status, duration, and TTFT/TPOT for streams). That
  write is what puts it in the governance tier. `compose-governance.yaml` gates
  Postgres on the tier.

**Prompt retention:** off. Access-log detail defaults to `metadata`; the configs
never set `frontendPolicies.accessLog.database.llm: full`, so no prompt or
completion body reaches the database.

**Auth:** virtual API keys (`llm.policies.apiKey`, `mode: strict`). The key is a
fixed, non-secret value in the config, like Bifrost, Kong and Portkey, because
agentgateway has no unauthenticated mint API. A request without a valid key is
`401`.

**Observability:** Prometheus metrics are on the stats listener (`:15020`),
loopback-only inside the container, not on the proxy port; there is no
per-response timing header. Reports therefore compare end-to-end rate and
latency, and the governance tier reconciles token totals against
`request_logs`.

**Cost:** `cost` in `request_logs` is populated only when a model cost catalog
is configured; without one it stays empty, so the budget/spend columns are not
read for this target.
