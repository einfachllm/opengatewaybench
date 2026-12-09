# 03-ramp-to-break.js – gomodel – profile large – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.71 | 1.03 | 1.50 | 1.45 | – | – | 41.7% | 51.3% | 10.59 | 50.7 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.71 | 1.03 | 1.51 | 1.46 | – | – | 41.6% | 51.4% | 10.58 | 53.6 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.71 | 0.98 | 1.18 | 1.13 | – | – | 43.4% | 53.6% | 10.14 | 51.8 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.71** | **1.03** | **1.50** | **1.45** | **–** | **–** | **41.7%** | **51.4%** | **10.58** | **51.8 MiB** | 0 | |

- Footprint: cold start **1,121 ms**, idle gateway memory **12.6 MiB**, stack image **161 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.81 |
| 200 rps | 200 | 200 | 1.75 |
| 300 rps | 300 | 300 | 1.59 |
| 400 rps | 400 | 400.0 | 1.43 |
| 500 rps | 500 | 500 | 1.41 |
| 600 rps | 600 | 600 | 1.39 |
| 700 rps | 700 | 700.0 | 1.34 |
| 800 rps | 800 | 800 | 1.24 |
| 900 rps | 900 | 900 | 1.23 |
| 1000 rps | 1,000 | 1,000.0 | 1.18 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

