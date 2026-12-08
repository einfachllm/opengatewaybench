# 03-ramp-to-break.js – litellm – profile capacity – 1 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=4, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 394.2 | 186.6 | 52.68% | 1,859.3 | 52,738.1 | 57,438.5 | 57,438.4 | 551.04 | 1,229.48 | 379.6% | 388.6% | 1.01 | 5,103.6 MiB | 829,284 | pass |
| **median** | **394.2** | **186.6** | **52.68%** | **1,859.3** | **52,738.1** | **57,438.5** | **57,438.4** | **551.04** | **1,229.48** | **379.6%** | **388.6%** | **1.01** | **5,103.6 MiB** | 829,284 | |

- Footprint: cold start **19,679 ms**, idle gateway memory **5,092.4 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **38.33%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 270.4 | 66,908.4 |
| 1500 rps | 1,500 | 415.1 | 106,753.9 |
| 2500 rps | 2,500 | 395.4 | 54,874.1 |
| 3500 rps | 3,500 | 371.6 | 57,870.2 |
| 4500 rps | 4,500 | 401.1 | 105,920.6 |
| 5500 rps | 5,500 | 376.1 | 58,024.8 |
| 6500 rps | 6,500 | 448.2 | 50,982.3 |
| 7500 rps | 7,500 | 358.1 | 29,758.8 |

Highest level meeting the SLO per repetition: –; median **– req/s**.

