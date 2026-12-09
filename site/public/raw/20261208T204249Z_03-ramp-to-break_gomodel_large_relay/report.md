# 03-ramp-to-break.js – gomodel – profile large – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.68 | 0.95 | 1.41 | 1.36 | – | – | 34.3% | 34.3% | 15.86 | 57.0 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.68 | 0.95 | 1.41 | 1.36 | – | – | 34.2% | 34.2% | 15.91 | 54.3 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.67 | 0.94 | 1.30 | 1.24 | – | – | 35.1% | 35.1% | 15.47 | 54.0 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.68** | **0.95** | **1.41** | **1.36** | **–** | **–** | **34.3%** | **34.3%** | **15.86** | **54.3 MiB** | 0 | |

- Footprint: cold start **899 ms**, idle gateway memory **12.6 MiB**, stack image **18 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.75 |
| 200 rps | 200 | 200 | 1.71 |
| 300 rps | 300 | 300 | 1.57 |
| 400 rps | 400 | 400.0 | 1.40 |
| 500 rps | 500 | 500 | 1.11 |
| 600 rps | 600 | 600 | 1.14 |
| 700 rps | 700 | 700 | 1.08 |
| 800 rps | 800 | 800 | 1.14 |
| 900 rps | 900 | 900 | 1.06 |
| 1000 rps | 1,000 | 1,000.0 | 1.10 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

