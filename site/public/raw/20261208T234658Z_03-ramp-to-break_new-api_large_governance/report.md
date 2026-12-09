# 03-ramp-to-break.js – new-api – profile large – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 1.49 | 2.87 | 6.65 | 6.52 | – | – | 94.3% | 142.2% | 3.82 | 106.1 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 1.22 | 2.17 | 2.50 | 2.45 | – | – | 90.0% | 124.1% | 4.38 | 91.7 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 1.47 | 2.25 | 2.58 | 2.54 | – | – | 92.0% | 139.0% | 3.91 | 96.5 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **1.47** | **2.25** | **2.58** | **2.54** | **–** | **–** | **92.0%** | **139.0%** | **3.91** | **96.5 MiB** | 0 | |

- Footprint: cold start **1,776 ms**, idle gateway memory **65.6 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 3.02 |
| 200 rps | 200 | 200 | 2.70 |
| 300 rps | 300 | 300 | 2.49 |
| 400 rps | 400 | 400 | 3.99 |
| 500 rps | 500 | 500 | 2.46 |
| 600 rps | 600 | 600 | 2.45 |
| 700 rps | 700 | 700 | 2.47 |
| 800 rps | 800 | 800 | 2.46 |
| 900 rps | 900 | 900.0 | 2.66 |
| 1000 rps | 1,000 | 1,000 | 2.47 |

Highest level meeting the SLO per repetition: 500, 1,000, 300; median **500 req/s**.

