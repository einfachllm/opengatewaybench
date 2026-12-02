---
title: Methodology
---

# Methodology

The rules every number on this site follows.

## Setup

| Parameter | Value |
|---|---|
| Test | Chat completions, no streaming (`01-chat-nonstream`) — the only test so far |
| Load | constant **200 req/s** arrival rate ([k6](https://k6.io)) |
| Duration | 30 s warm-up (excluded) + 120 s measured |
| Repetitions | 3, median reported, none dropped |
| Upstream | `fake-llm`, a deterministic OpenAI-compatible server answering in ~0 ms |
| Gateway limits | 1 pinned core, own memory cap, swap off — never shares a core with k6 |
| State | containers and database recreated before every repetition |

**Constant arrival rate**, not constant users: a slow gateway shows up as
higher latency and dropped requests instead of quietly receiving less load.

## Fairness rules

1. **Pinned images.** Each target is a published image pinned by digest. Runs
   that were not are flagged *source build*.
2. **Recommended config.** Each target is set up the way its own docs recommend.
   Deviations (e.g. a larger memory limit) are listed in its `NOTES.md`.
3. **Same workload.** Same scenario, rate, prompt and model for all. If a target
   cannot keep up, that is the result.
4. **Missing is not zero.** Anything a build does not expose (an endpoint, a
   timing header, a metric) is reported as *not available*, never as a zero.
5. **Both directions.** The repository is maintained by the vendor of one
   target (einfachllm). Its results follow the same rules, losses included.

## Limits

- One machine and a fake upstream: this is **gateway overhead**, not production latency.
- No TLS, ingress or multi-node setup.
- Timing headers (e.g. LiteLLM vs einfachllm) measure different spans and are not comparable.
- Three repetitions support a median, not a confidence interval.

## Add a gateway

Create `targets/<name>/` with a `compose.yaml` (service `gateway`, port 8000,
pinned by digest), a `target.sh`, the model config and a `NOTES.md`. Details
are in the [README](https://github.com/einfachllm/opengatewaybench#readme).
