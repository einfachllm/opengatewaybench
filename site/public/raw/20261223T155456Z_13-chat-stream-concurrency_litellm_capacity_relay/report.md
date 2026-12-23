# 13-chat-stream-concurrency.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 93.9 | 66.5 | 29.20% | 5,673.0 | 17,010.2 | 22,276.0 | 16,245.0 | 492.53 | 1,127.89 | 387.3% | 390.9% | 0.24 | 5,103.6 MiB | 0 | n/a (ramp) |
| r2 | 98.3 | 66.4 | 32.45% | 5,704.1 | 16,469.6 | 19,068.9 | 12,388.1 | 529.66 | 1,069.12 | 391.7% | 394.7% | 0.25 | 5,102.6 MiB | 0 | n/a (ramp) |
| **median** | **96.1** | **66.4** | **30.83%** | **5,688.6** | **16,739.9** | **20,672.4** | **14,316.5** | **511.10** | **1,098.50** | **389.5%** | **392.8%** | **0.24** | **5,103.1 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 1,686.9 ms / p99 15,156.4 ms**, **TPOT p50 27.75 ms / p99 137.85 ms**, clumped responses **0**
- Footprint: cold start **14,880 ms**, idle gateway memory **4,346.9 MiB**, stack image **683 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 114.3 | 10,286.3 |
| 1000 streams | 1,000 | 97.7 | 22,703.8 |
| 2000 streams | 2,000 | 21.8 | 11,649.9 |

Highest level meeting the SLO per repetition: –, –; median **– VUs**.

