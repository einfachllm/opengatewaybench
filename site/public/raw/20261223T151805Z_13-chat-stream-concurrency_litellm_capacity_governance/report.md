# 13-chat-stream-concurrency.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 95.7 | 59.5 | 37.88% | 6,481.5 | 18,053.6 | 19,551.3 | 15,474.2 | 443.13 | 1,123.04 | 373.1% | 379.8% | 0.25 | 5,118.0 MiB | 0 | n/a (ramp) |
| r2 | 99.2 | 60.7 | 38.81% | 6,241.1 | 17,053.9 | 19,160.8 | 15,412.1 | 474.18 | 1,123.02 | 383.7% | 389.2% | 0.25 | 5,115.9 MiB | 0 | n/a (ramp) |
| **median** | **97.4** | **60.1** | **38.34%** | **6,361.3** | **17,553.7** | **19,356.1** | **15,443.1** | **458.66** | **1,123.03** | **378.4%** | **384.5%** | **0.25** | **5,116.9 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 1,811.0 ms / p99 12,534.5 ms**, **TPOT p50 27.92 ms / p99 124.75 ms**, clumped responses **0**
- Footprint: cold start **14,854 ms**, idle gateway memory **4,348.9 MiB**, stack image **683 MiB**
- Usage accounting token loss vs fake-llm ground truth: **41.46%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 113.3 | 16,089.5 |
| 1000 streams | 1,000 | 88.0 | 20,195.4 |
| 2000 streams | 2,000 | 37.5 | 13,707.7 |

Highest level meeting the SLO per repetition: –, –; median **– VUs**.

