# 04-agentic-payloads.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 225.8 | 195.7 | 13.30% | 2,340.2 | 27,572.2 | 40,150.0 | 40,149.9 | 893.25 | 1,617.22 | 361.5% | 365.9% | 0.62 | 5,119.0 MiB | 52,058 | n/a (ramp) |
| r2 | 219.8 | 182.5 | 16.98% | 2,273.9 | 32,689.7 | 41,853.0 | 41,852.8 | 832.02 | 1,531.95 | 383.1% | 387.8% | 0.57 | 5,096.4 MiB | 52,398 | n/a (ramp) |
| **median** | **222.8** | **189.1** | **15.14%** | **2,307.0** | **30,130.9** | **41,001.5** | **41,001.3** | **862.63** | **1,574.58** | **372.3%** | **376.9%** | **0.59** | **5,107.7 MiB** | 52,228 | |

- Footprint: cold start **14,924 ms**, idle gateway memory **4,346.9 MiB**, stack image **683 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 312 | 42,694.3 |
| 1000 rps | 1,000 | 175.5 | 4,194.9 |
| 2000 rps | 2,000 | 137.9 | 4,811.2 |

Highest level meeting the SLO per repetition: –, –; median **– req/s**.

