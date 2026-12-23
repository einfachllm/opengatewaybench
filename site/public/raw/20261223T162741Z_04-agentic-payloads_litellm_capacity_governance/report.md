# 04-agentic-payloads.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 183.7 | 147.2 | 19.89% | 1,901.2 | 32,752.1 | 42,223.0 | 42,222.9 | 677.28 | 1,414.91 | 376.1% | 381.9% | 0.48 | 5,084.2 MiB | 54,643 | n/a (ramp) |
| r2 | 221.5 | 185.8 | 16.14% | 2,202.5 | 32,081.6 | 40,704.5 | 40,704.4 | 817.55 | 1,472.96 | 381.4% | 386.9% | 0.57 | 5,096.4 MiB | 52,353 | n/a (ramp) |
| **median** | **202.6** | **166.5** | **18.01%** | **2,051.9** | **32,416.8** | **41,463.8** | **41,463.6** | **747.42** | **1,443.93** | **378.7%** | **384.4%** | **0.53** | **5,090.3 MiB** | 53,498 | |

- Footprint: cold start **14,973 ms**, idle gateway memory **4,348.4 MiB**, stack image **683 MiB**
- Usage accounting token loss vs fake-llm ground truth: **54.89%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 293.7 | 42,759.6 |
| 1000 rps | 1,000 | 140.5 | 3,160.3 |
| 2000 rps | 2,000 | 127.6 | 5,054.3 |

Highest level meeting the SLO per repetition: –, –; median **– req/s**.

