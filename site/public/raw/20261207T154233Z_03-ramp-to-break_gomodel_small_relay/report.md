# 03-ramp-to-break.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.68 | 5.36 | 23.2 | 23.0 | – | – | 24.8% | 24.8% | 21.93 | 50.7 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.68 | 5.60 | 26.3 | 25.5 | – | – | 24.8% | 24.8% | 21.93 | 50.6 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.68 | 5.49 | 24.9 | 24.6 | – | – | 24.8% | 24.8% | 21.93 | 55.2 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.68** | **5.49** | **24.9** | **24.6** | **–** | **–** | **24.8%** | **24.8%** | **21.93** | **50.7 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.43 ms**, **Δp99 23.82 ms**
- Footprint: cold start **873 ms**, idle gateway memory **11.2 MiB**, stack image **18 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 2.01 |
| 200 rps | 200 | 200 | 2.52 |
| 300 rps | 300 | 300 | 2.29 |
| 400 rps | 400 | 400 | 3.38 |
| 500 rps | 500 | 500 | 5.38 |
| 600 rps | 600 | 600 | 9.23 |
| 700 rps | 700 | 700 | 14.8 |
| 800 rps | 800 | 800 | 23.1 |
| 900 rps | 900 | 900 | 26.3 |
| 1000 rps | 1,000 | 1,000.0 | 51.3 |

Highest level meeting the SLO per repetition: 800, 800, 800; median **800 req/s**.

