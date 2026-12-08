# 03-ramp-to-break.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.75 | 5.87 | 23.5 | 23.3 | – | – | 31.3% | 47.0% | 11.58 | 54.6 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.74 | 5.73 | 23.6 | 23.3 | – | – | 31.1% | 46.3% | 11.73 | 52.4 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.74 | 5.87 | 23.8 | 23.5 | – | – | 31.1% | 46.4% | 11.71 | 51.8 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.74** | **5.87** | **23.6** | **23.3** | **–** | **–** | **31.1%** | **46.4%** | **11.71** | **52.4 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.48 ms**, **Δp99 22.09 ms**
- Footprint: cold start **1,137 ms**, idle gateway memory **11.1 MiB**, stack image **161 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 2.31 |
| 200 rps | 200 | 200 | 2.59 |
| 300 rps | 300 | 300 | 2.68 |
| 400 rps | 400 | 400 | 3.71 |
| 500 rps | 500 | 500 | 5.94 |
| 600 rps | 600 | 600.0 | 10.2 |
| 700 rps | 700 | 700 | 16.0 |
| 800 rps | 800 | 800.1 | 21.7 |
| 900 rps | 900 | 900 | 33.7 |
| 1000 rps | 1,000 | 1,000.0 | 48.2 |

Highest level meeting the SLO per repetition: 800, 800, 800; median **800 req/s**.

