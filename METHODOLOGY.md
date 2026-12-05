# Methodology

The rules a number in this repository must satisfy. They exist because a
benchmark of gateways is easy to tilt: one target on a bigger box, spend
logging silently disabled on one proxy while enabled on another, upstream
response IDs colliding in audit tables, or back-to-back trials drifting with
host thermals.

## Scenarios (`scenarios/00..13`)

- **`00-baseline-fake`**: Direct load against `fake-llm` (bypassing the gateway)
  on the same profile and cores. Establishes the rig floor so `tools/report.py`
  and `tools/publish.py` compute **net gateway latency (`Δp50`, `Δp99`)** without
  relying on incompatible vendor timing headers.
- **`01-chat-nonstream` / `02-chat-stream`**: OpenAI `POST /v1/chat/completions`
  (non-streamed and SSE streamed with `include_usage: true`), measuring
  end-to-end latency, `stream_ttft_ms`, `stream_tpot_ms`, and chunk-buffering
  clumping (`stream_clumped_responses`).
- **`03-ramp-to-break`**: Stepped open-loop arrival-rate sweep reporting
  `best_step_target` — the highest rate where the hold window and every prior
  step meet the latency and error SLO.
- **`04-agentic-payloads`**: 64 KiB multi-turn agentic context with 24 JSON
  Schema `tools` definitions against `fake-tools` (returning structured
  `tool_calls`), exposing JSON serialization, schema validation, and GC tail
  latency.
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
- **`12-failover-chaos`**: Upstream fault masking (`fake-failover`: seeded PRNG
  10% HTTP 503 on `fake-flaky` → `fake-fast`), tail-latency brownouts
  (`fake-brownout`), and mid-stream SSE disconnects (`fake-stream-drop`).
- **`13-chat-stream-concurrency`**: Closed-loop streamed concurrency. Each VU
  holds one SSE stream open, stepped 10 → 100 streams, and the report names the
  highest level that still met the SLO. Unlike every scenario above, its load
  unit is **streams, not req/s**: a slow gateway shows up as higher
  time-to-completion, not dropped iterations, so its figures are not read
  against an arrival rate.

Constant arrival rate, not constant VUs: if the gateway slows down, that shows
up as latency and dropped iterations instead of quietly lowering the load —
except in `13`, where fixed VUs *are* the load (closed loop) and the unit is
carried separately so its numbers are never compared to a req/s run.

## Capability tiers (`--mode relay|governance`)

Comparing a stateless proxy (`enable_logging: false` / DB-less) against a
gateway writing per-request Postgres spend logs without labeling the difference
conflates architecture with workload. Every run records `"tier"` (`governance`
or `relay`):

- `./run.sh ... -t litellm --mode relay` switches LiteLLM to
  `config-relay.yaml` (`disable_spend_logs: true`) for stateless parity, while
  default `litellm` runs in `governance` mode with `LiteLLM_SpendLogs` reconciled
  against `fake-llm`.
- `./run.sh ... -t bifrost --mode governance` enables Bifrost's SQLite
  `logs_store` with prompt/response content capture (`disable_content_logging:
  false`, `log_retention_days: 30`), while default `bifrost` runs in `relay`
  mode (`enable_logging: false`) and keeps content logging off.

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
  `campaign` executes Round 1 across all targets in randomized order, Round 2
  reshuffled, and Round 3 reshuffled, logging the schedule to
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
