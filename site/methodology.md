---
title: Methodology
---

# Methodology

The rules every number on this site follows.

## Tests

A test is a scenario plus a load shape. Two are measured today; the rest are
listed so the plan is public. `expected` means no result exists yet — a test
with no rows is not a missing measurement.

| id | test | what the client sends | load | streaming | status |
|---|---|---|---|---|---|
| `01` | Chat completions | OpenAI `POST /v1/chat/completions` | constant 200 req/s, 30 s warm-up + 120 s measured | no | measured |
| `08` | Anthropic Messages | Anthropic `POST /v1/messages` | same load shape as `01` | no | measured |
| `02` | Chat completions | OpenAI `POST /v1/chat/completions` | same load shape as `01` | yes (SSE) | expected |
| `03` | Capacity ramp | OpenAI chat | stepped 100 → 1,000 req/s in 100 req/s steps, 60 s per step | no | expected |
| `05` | Soak | OpenAI chat | constant 100 req/s for 3,600 s | no | expected |
| — | Concurrency | OpenAI chat | fixed number of concurrent clients | no | expected |
| — | Spike | OpenAI chat | step up and down around the steady rate | no | expected |
| — | Failover | OpenAI chat | one upstream fails mid-run | no | expected |

Ids are the scenario file prefixes under `scenarios/`; `—` means the test is
planned but has no file yet. `00-baseline`, the fake upstream without a
gateway, is used as a floor when diagnosing a run, not as a target.

## Setup

What is the same for every measured test:

| Parameter | Value |
|---|---|
| Load generator | [k6](https://k6.io), constant arrival rate (open loop) |
| Repetitions | 3, median reported, none dropped |
| Upstream | `fake-llm`, a deterministic server speaking both request shapes and answering in ~0 ms; model names select a timing profile |
| Gateway limits | 1 pinned core, own memory cap, swap off — never shares a core with k6 |
| State | containers and database recreated before every repetition |
| Isolation | one target at a time, same host and limits for all |

**Constant arrival rate**, not constant users: a slow gateway shows up as
higher latency and dropped requests instead of quietly receiving less load.

## Fairness rules

1. **Pinned images.** Each target is a published image pinned by digest. Runs
   that were not are flagged *source build*.
2. **Recommended config.** Each target is set up the way its own docs recommend.
   Deviations (e.g. a larger memory limit) are listed in its `NOTES.md`.
3. **Same workload.** Same scenario, rate, prompt and model for all. If a target
   cannot keep up, that is the result.
4. **Both directions.** The repository is maintained by the vendor of one
   target (einfachllm). Its results follow the same rules, losses included.

## Limits

- One machine and a fake upstream: this is **gateway overhead**, not production latency.
- No TLS, ingress or multi-node setup.
- Only tests marked `measured` have numbers; an `expected` test has no result
  yet, and its absence is neither a pass nor a failure.
- Timing headers (e.g. LiteLLM vs einfachllm) measure different spans and are not comparable.
- Three repetitions support a median, not a confidence interval.

## Add a gateway

Create `targets/<name>/` with a `compose.yaml` (service `gateway`, port 8000,
pinned by digest), a `target.sh`, the model config and a `NOTES.md`. Details
are in the [README](https://github.com/einfachllm/opengatewaybench#readme).
