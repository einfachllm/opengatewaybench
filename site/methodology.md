---
title: Methodology
---

# Methodology

The rules every number on this site follows.

## The tests

Every gateway runs the same tests, plus one baseline without a gateway. They use
OpenAI `POST /v1/chat/completions`, except `17`, which uses Anthropic
`POST /v1/messages`.

| id | test | load | limit |
|---|---|---|---|
| `00` | Baseline, no gateway | 200 req/s | none |
| `03` | Ramp: small requests | 500 to 25,000 req/s | p99 ≤ 25 ms, errors ≤ 1% |
| `04` | Agentic: 64 KB, 24 tools | 500 to 10,000 req/s | p99 ≤ 50 ms, errors ≤ 1% |
| `12` | Failover: main model fails 20% of requests | 500 req/s | none, errors and p99 are reported |
| `13` | Streaming | 500 to 6,500 open streams | p99 ≤ 3 s, errors ≤ 1% |
| `17` | Streaming, Anthropic Messages | 500 to 6,500 open streams | p99 ≤ 3 s, errors ≤ 1% |

- Levels are uneven, so a result means "at least this level, less than the next".
- A gateway must also reach 95% of the requested rate in `03` and `04`.
- A ramp stops two levels after the first failed one.
- `13` and `17` also run without a gateway, on the same cores and levels. The
  results page shows how much higher each gateway's p99 is. Where the two runs
  without a gateway differ by more than 20 ms, it shows only the full p99. This is
  the case at 6,500 streams, where the test setup reaches its own limit.
- CPU and RAM are read while the ramp holds 1,000 req/s, so all gateways are
  compared under the same load.

## Strict capability tiers (`governance` vs `relay`)

AI gateways differ fundamentally in what they do on the request path. Campaigns
require an explicit `-m relay` or `-m governance` flag so tiers are never mixed.
The dividing line is **per-request database writes**, not whether a database
exists at all — a target may hold keys in memory, SQLite, or Postgres and still
be a *relay* as long as a served request persists no row.

- **Strict `relay` tier:** the request path performs **zero database writes** (`agentgateway`, `bifrost`, `gomodel`, `kong`, `litellm`, `portkey`).
- **Strict `governance` tier:** a per-request **usage/cost/metadata row** is persisted to the rig's **Postgres** (`PG_CPUSET`), with **prompt/response body and header logging disabled on every target** (`agentgateway`, `bifrost`, `einfachllm`, `gomodel`, `litellm`, `new-api`).

Results are shown in one table per tier, and dual-mode targets (`agentgateway`, `bifrost`, `gomodel`, `litellm`) can be measured in either
tier via `./run.sh ... --mode relay|governance`.

### Relay tier — settings per gateway

| gateway | per-request DB writes | key store | rate limits / budgets | notable settings |
|---|---|---|---|---|
| `bifrost` | none | SQLite config store (read-only on the path) | none | logging off (`logs_store` disabled); virtual-key auth |
| `gomodel` | none | SQLite (`auth_keys` only) | none enabled | logging + usage tracking off |
| `kong` | none | declarative config in memory | none (no rate-limit plugin) | DB-less (`KONG_DATABASE: off`), HS256 JWT |
| `litellm` | none | **Postgres** (key tables still run) | `rpm: 600` on `fake-limited` only | `disable_spend_logs` / `disable_error_logs`; no per-request spend rows |
| `portkey` | none | n/a | none | OSS build has **no inbound auth** |
| `agentgateway` | none (no database configured) | static virtual keys in `config.yaml` | none | strict `apiKey`; custom provider translates chat/Messages/Responses |

Relay means the *request* persists no row, not that the target is DB-free:
`litellm` keeps a Postgres container for virtual keys, and `bifrost`/`gomodel`
keep a local SQLite store — all without writing per request.

### Governance tier — settings per gateway

| gateway | rows written per request | prompt/response body stored | key store | rate limits / budgets | notable settings |
|---|---|---|---|---|---|
| `einfachllm` | one usage row (+ hourly rollups) | **no** (audit content off by default) | Postgres | none in these tests | usage sink always on; `Server-Timing` split; Prometheus |
| `bifrost` | one metadata log row | **no** (`disable_content_logging`) | Postgres config store | none | Postgres logs store; virtual-key auth enforced |
| `gomodel` | request log + usage row | **no** (bodies/headers off) | Postgres | none enabled | Postgres storage; 30-day retention |
| `litellm` | one spend-log row | **no** (prompt storage not enabled) | Postgres | none in these tests | Postgres `LiteLLM_SpendLogs` |
| `new-api` | one consume-log row | **no** (verified `content: null`) | Postgres (+ token cache) | all global limits disabled | batched consume logs; `CountToken` off |
| `agentgateway` | one `request_logs` row | **no** (access-log detail `metadata`) | Postgres | none | token counts, cost, TTFT/TPOT per row |

Governance is **not one write model**: `gomodel` writes two rows per request
while the others write one, and `einfachllm`/`new-api`/`litellm` persist billing
fields that `bifrost` does not. Read governance rows with that per-target write
cost in mind.

## Setup

What is the same for every measured test:

| Parameter | Value |
|---|---|
| Load generator | [k6](https://k6.io), constant arrival rate per level; `13` and `17` hold a number of open streams |
| Repetitions | 2, in random order. Both values are shown when they differ |
| Upstream | `fake-llm`, deterministic Rust server speaking OpenAI Chat, OpenAI Responses, and Anthropic Messages (stream + non-stream) with unique monotonic response IDs |
| Gateway limits | 4 cores and 5 GB of RAM, pinned cores that are never shared with k6, swap off |
| State | Containers and database volume recreated before every repetition |
| Derived metrics | Stack CPU/memory, CPU efficiency (`req/s` per 1% stack CPU), net latency `Δp50`/`Δp99` vs Scenario `00`, cold-start readiness, and DB token-accounting loss |

**Constant arrival rate**, not constant users (except in `13` and `17`): a slow gateway shows up as
higher latency and dropped requests instead of quietly receiving less load.

## Fairness rules

1. **Pinned images.** Each target is a published image pinned by digest. Runs
   that were not are flagged *source build*.
2. **Recommended config & explicit tiers.** Each target is set up the way its
   own docs recommend, with capability tier (`governance` vs `relay`) shown
   separately.
3. **Same workload.** Same scenario, rate, prompt and model for all. If a target
   cannot keep up, that is the result.
4. **Both directions.** The repository is maintained by the vendor of one
   target (einfachllm). Its results follow the same rules, losses included.

## Limits

- One machine and a fake upstream: this is **gateway overhead**, not production latency.
- No TLS, ingress or multi-node setup.
- Timing headers (e.g. LiteLLM vs einfachllm) measure different spans; use
  Scenario `00` net latency (`Δp50` / `Δp99`) and end-to-end `p99` for
  cross-target comparisons.
- Two repetitions show whether a result is stable, but cannot identify an outlier.

## Contribute results

Run the same harness on your machine and send us the results. The rules and
commands are in
[CONTRIBUTING.md](https://github.com/einfachllm/opengatewaybench/blob/main/CONTRIBUTING.md).

## Add a gateway

Create `targets/<name>/` with a `compose.yaml` (service `gateway`, port 8000,
pinned by digest), a `target.sh`, the model config and a `NOTES.md`. Details
are in the [README](https://github.com/einfachllm/opengatewaybench#readme).
