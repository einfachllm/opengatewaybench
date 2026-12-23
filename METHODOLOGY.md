# Methodology

The rules a number in this repository must satisfy. They exist because a
benchmark of gateways is easy to tilt: one target on a bigger box, spend
logging silently disabled on one proxy while enabled on another, upstream
response IDs colliding in audit tables, or back-to-back trials drifting with
host thermals.

## Published scenarios

Five scenarios are published, all on the `capacity` profile, with **two
repetitions** in interleaved random order. The reported value is the mean of the
two, and the spread between them is published with it. Two repetitions cannot
identify an outlier: treat a cell whose repetitions disagree by more than one
ramp step as unsettled, and repeat it.

- **`00-baseline-fake`**: direct load against `fake-llm`, bypassing the gateway,
  on the same profile and cores. It is the rig floor for net latency.
- **`03-ramp-to-break`**: stepped open-loop arrival rate of small OpenAI chat
  requests. The result is `best_step_target`, the highest rate at which that
  step and every earlier one met the latency and error SLO.
- **`04-agentic-payloads`**: the same kind of ramp with 64 KiB multi-turn bodies
  and 24 JSON Schema `tools`, against an upstream without simulated delay.
- **`12-failover-chaos`**: the primary upstream fails 20% of requests (seeded
  PRNG, HTTP 500) and a healthy fallback is configured. It reports the errors the
  client still sees, the added latency and the upstream amplification.
- **`13-chat-stream-concurrency`**: closed-loop count of open SSE streams, in
  steps. Its load unit is **streams, not req/s**.

**Ramp levels.** Ramps start at 500 and use uneven steps, so a result means "at
least this level, and less than the next one". A target that misses the SLO at
the first level is reported as `< 500`.

**Early stop.** A ramp ends once the first step that misses the SLO and the two
after it have run (`STOP_AFTER_FAILED=3`), because later steps cannot change the
result. The same rule applies to every target, so the offered load is never
lowered for one of them.

**Not supported is N/A.** A gateway whose measured build has no such feature is
skipped for that scenario and shown as N/A, never as a score. Today that is kong
in `12`: model failover needs the Enterprise-only `ai-proxy-advanced` plugin.

**Failover is configured, not assumed.** Each target uses its own documented
mechanism: a routing alias (einfachllm, litellm, gomodel), channel priority with
one retry (new-api), a request field (bifrost), a request header (portkey), or a
virtual model with one retry (agentgateway, from a config mounted for this
scenario only, because retries buffer request bodies).

## Unpublished scenarios

These stay runnable via `./run.sh run <id>`; `publish` skips them. `01`/`02` are
fixed-rate chat, superseded by the ramps. `08`..`11` check that a dialect works
rather than how fast it is. `05` is for release candidates.

- **`01-chat-nonstream` / `02-chat-stream`**: OpenAI chat at a fixed rate,
  non-streamed and SSE streamed.
- **`05-soak`**: 1-hour constant-rate endurance test split into `SLICES` hold
  windows to surface memory leaks, connection-pool exhaustion, and DB bloat.
- **`06-multi-tenant`**: Zipf-skewed (`s=1.1`) virtual-key pool (200 distinct
  keys minted via `target_mint_keys`) plus post-run **Postgres token-accounting
  reconciliation** against `fake-llm /stats` ground truth (`accounting_loss_rate`).
- **`07-rate-limits`**: Drives 3,000 req/min against a 600 req/min model ceiling
  (`fake-limited`), measuring HTTP 429 enforcement accuracy and multi-replica
  quota overshoot (`quota_overshoot_pct`).
- **`08-messages-nonstream` / `09-messages-stream`**: Anthropic
  `POST /v1/messages` (non-streamed and SSE streamed), badging whether each
  target `translated` to OpenAI or `passthrough`-relayed Anthropic payloads.
- **`10-responses-nonstream` / `11-responses-stream`**: OpenAI
  `POST /v1/responses` (non-streamed and semantic SSE events).
- **`14-budget-limits`** (einfachllm only): a model carrying **both** a money
  budget and an rpm ceiling is driven just above the cap, so the 429s are
  classified by `error.type` — `insufficient_quota` (budget) vs
  `rate_limit_exceeded` (rpm) — proving which ceiling wins and that neither
  leaks.
- **`15-team-budget`** (einfachllm only): many keys in **one team** share a
  lifetime budget; high-churn (`fake-fast`) or deep-concurrency
  (`fake-realistic`) load measures **overspend** (served × cost vs the ceiling)
  — locally and with `--replicas N`, where the Postgres spend ledger must hold
  across pods.
- **`16-sink-capacity`** (einfachllm only): steps the arrival rate and, from the
  per-second per-replica `/metrics` sink series (queue depth, dropped), reports
  the rate at which the async usage sink starts to fall behind (`queue_depth`
  climbing) versus dropping rows — separating a throughput backlog from data
  loss.

Constant arrival rate, not constant VUs: if the gateway slows down, that shows
up as latency and dropped iterations instead of quietly lowering the load —
except in `13`, where the VUs *are* the load (closed loop).

## Strict capability tiers (`--mode relay|governance`)

Comparing a proxy that persists nothing per request against a gateway that
writes a cost/usage row for every request, without separating the two,
conflates architecture with workload. The dividing line is **per-request
database writes**, not whether a database exists at all: a target may hold keys
in an in-memory, SQLite, or Postgres store and still be a *relay* as long as a
request persists no row. Every target declares `TARGET_SUPPORTED_MODES`, and
`./run.sh campaign` **requires** `-m relay` or `-m governance` so a campaign
never mixes tiers.

- **Strict `relay` tier** — hot path performs **zero per-request DB writes**
  (request/usage/body logging off; keys cached in memory or a local store).
- **Strict `governance` tier** — a per-request **usage/cost/metadata row** is
  persisted to the rig's **Postgres** on `PG_CPUSET`, with **full
  prompt/response body and header logging disabled on every target**.

Targets that cannot satisfy a tier's contract fail fast if invoked with that
`--mode` (e.g., `einfachllm`/`new-api` reject `--mode relay`; `kong`/`portkey`
reject `--mode governance`; `agentgateway`/`bifrost`/`gomodel`/`litellm` support
both, with the tier chosen by their config).

### Relay tier — what each gateway persists

| gateway | per-request DB writes | key store | rate limits / budgets | notable settings |
|---|---|---|---|---|
| `bifrost` | none | SQLite config store (`/tmp/config.db`), read-only on the path | none | `enable_logging: false`, `logs_store.enabled: false`; virtual-key auth |
| `gomodel` | none | SQLite (`auth_keys` only) | none enabled | `LOGGING_ENABLED=false`, `USAGE_ENABLED=false` |
| `kong` | none | declarative `kong.yaml` loaded in memory | none (no `rate-limiting` plugin) | `KONG_DATABASE: off` (DB-less), HS256 JWT |
| `litellm` | none | **Postgres** (`LiteLLM_*` key tables still run) | `rpm: 600` on `fake-limited` only | `config-relay.yaml`: `disable_spend_logs: true`, `disable_error_logs: true` |
| `portkey` | none | n/a | none | OSS build has **no inbound auth**; provider chosen by request header |
| `agentgateway` | none (`config.yaml` has no database) | static virtual keys in `config.yaml` | none | `llm.policies.apiKey` strict; `custom` provider translates chat/Messages/Responses |

Note the nuance: `litellm` keeps a Postgres container in relay mode (virtual
keys need it) but writes **no per-request spend/error rows**; `gomodel`/`bifrost`
keep a local SQLite store for keys. "Relay" means the *request* leaves no row,
not that the target is DB-free.

### Governance tier — what each gateway persists

| gateway | rows written per request | prompt/response body stored | key store | rate limits / budgets | notable settings |
|---|---|---|---|---|---|
| `einfachllm` | one `usage_logs` row (+ hourly rollups) | **no** (`audit_content` off by default) | Postgres | `fake-limited` 600/min (scenario `07` only) | usage sink is always on — its `enabled` switch is inert in this build; `Server-Timing: gateway,upstream`; Prometheus |
| `bifrost` | one `logs` row (metadata) | **no** (`disable_content_logging: true`) | Postgres `config_store` | none | `logs_store` Postgres; `enforce_auth_on_inference: true` |
| `gomodel` | one `request_logs` + one `usage` row | **no** (`LOGGING_LOG_BODIES=false`, `LOGGING_LOG_HEADERS=false`) | Postgres (`auth_keys`) | none enabled | `STORAGE_TYPE=postgresql`, `LOGGING_ENABLED=true`, `USAGE_ENABLED=true`, 30-day retention |
| `litellm` | one `LiteLLM_SpendLogs` row | **no** (`store_prompts_in_spend_logs` unset → default off) | Postgres | `fake-limited` 600/min (scenario `07` only) | `config.yaml`: Postgres `LiteLLM_SpendLogs`, `num_workers` = gateway cores |
| `new-api` | one consume `logs` row | **no** — verified `"content": null` in every consume log | Postgres (+ in-memory token cache) | all global/search/critical limits disabled | `SQL_DSN` Postgres, `BATCH_UPDATE_ENABLED=true`, `ERROR_LOG_ENABLED=false`, `CountToken=false` |
| `agentgateway` | one `request_logs` row (`config.database` set) | **no** (`accessLog.database.llm` stays `metadata`) | Postgres (`request_logs`) | none | `config-governance.yaml`; `input_tokens`/`output_tokens`/`cost`/TTFT/TPOT per row |

The governance column also shows that "governance" is **not one write model**:
`gomodel` writes two rows per request while the others write one, and
`einfachllm`/`new-api`/`litellm` persist billing fields while `bifrost` stores
only request metadata. Read governance numbers with that per-target write cost
in mind.

## How a run is controlled

- **Resource profiles** (`profiles/*.env`) pin each service to its own cores
  (`cpuset`) and cap it (`cpus`, memory with swap disabled). `./run.sh check`
  verifies non-overlapping gateway cores and warns on asymmetric big.LITTLE
  frequencies.
- **Unique upstream response IDs & seeded PRNG.** `fake-llm` stamps every
  response with a monotonically increasing ID (`chatcmpl-fake-<n>`,
  `msg-fake-<n>`, `resp-fake-<n>`) so gateways keying spend logs by upstream ID
  never collapse rows, and uses a deterministic SplitMix64 PRNG so fault bursts
  cannot synchronize with fixed worker pools.
- **Fresh state & operational footprint.** Containers and the database volume
  are recreated before every repetition. `run.sh` records `cold_start_ms` (from
  gateway container start to HTTP 200 readiness at 100 ms resolution), idle RSS
  (`idle_stats.jsonl`), and uncompressed Docker image size (`image_size_bytes`).
- **Interleaved randomized campaigns (`./run.sh campaign`).** Rather than running
  all repetitions of Target A followed by all repetitions of Target B,
  `campaign` executes Round 1 across all targets in randomized order and
  reshuffles for each further round, logging the schedule to
  `results/<profile>/campaign_<ts>.jsonl`.
- **Measured-window stats & CPU efficiency.** Container CPU and memory are
  trimmed to `phase:main` only, reporting both gateway-only and whole-stack
  totals alongside **`rps_per_stack_cpu_pct`** (`achieved_rps / stack_cpu_avg_pct`).

## Targets and fairness

1. **A published artifact.** Every target is a published image pinned by digest;
   `tools/publish.py` refuses unpinned builds.
2. **One owner per target.** Each `targets/<name>/` follows its own production
   docs, with deviations documented in `NOTES.md`.
3. **Absence is reported, not scored.** Unexposed headers or unsupported
   endpoints are recorded as *not available*, never as `0`.
4. **Same workload for everyone.** Offered rate is never lowered per target.
5. **Both directions are published.** All raw summaries, `meta.json`, container
   stats, and truncated logs are published under `site/public/raw/`.

## Adding a target

Create `targets/<name>/` with:

- `compose.yaml` defining service `gateway` on port 8000, pinned by digest,
  honoring `GATEWAY_CPUSET`, `GATEWAY_CPUS`, `GATEWAY_MEM`, and `CONTAINER_NOFILE`;
- `target.sh` defining `TARGET_HEALTH_PATH`, `TARGET_START_TIMEOUT`,
  `TARGET_TIER`, `target_build`, `target_mint_key`, `target_version`, plus
  optional `target_pre_up`, `target_mint_keys` (multi-tenant key pool),
  `target_query_usage` (DB token reconciliation), `TARGET_K6_ENV`,
  `TARGET_MESSAGES_K6_ENV`, and `TARGET_RESPONSES_K6_ENV`;
- model mappings for `fake-fast`, `fake-realistic`, `fake-slow`, `fake-flaky`,
  `fake-limited`, `fake-failover`, `fake-tools`, `fake-brownout`, and
  `fake-stream-drop`;
- `NOTES.md` documenting controls, tier defaults, and deviations.
