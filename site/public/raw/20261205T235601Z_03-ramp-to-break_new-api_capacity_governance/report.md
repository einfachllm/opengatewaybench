# 03-ramp-to-break.js – new-api – profile capacity – 1 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,278.7 | 1,278.7 | 0.00% | 4,456.9 | 9,544.8 | 12,112.5 | 12,112.5 | – | – | 94.7% | 277.8% | 4.60 | 897.5 MiB | 618,034 | pass |
| **median** | **1,278.7** | **1,278.7** | **0.00%** | **4,456.9** | **9,544.8** | **12,112.5** | **12,112.5** | **–** | **–** | **94.7%** | **277.8%** | **4.60** | **897.5 MiB** | 618,034 | |

- Footprint: cold start **1,282 ms**, idle gateway memory **66.2 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 2.13 |
| 1500 rps | 1,500 | 1,491.7 | 2,680.8 |
| 2500 rps | 2,500 | 1,557.4 | 10,577.4 |
| 3500 rps | 3,500 | 1,347.0 | 12,732.8 |
| 4500 rps | 4,500 | 1,389.2 | 12,702.7 |
| 5500 rps | 5,500 | 1,360.8 | 12,555.6 |
| 6500 rps | 6,500 | 1,390.2 | 12,500.8 |
| 7500 rps | 7,500 | 1,345.2 | 11,989.6 |

Highest level meeting the SLO per repetition: 500; median **500 req/s**.

