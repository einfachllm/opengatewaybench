# 03-ramp-to-break.js – gomodel – profile capacity – 1 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3,853.7 | 3,853.7 | 0.00% | 0.32 | 0.63 | 1.00 | 0.92 | – | – | 104.2% | 178.5% | 21.59 | 131.5 MiB | 0 | pass |
| **median** | **3,853.7** | **3,853.7** | **0.00%** | **0.32** | **0.63** | **1.00** | **0.92** | **–** | **–** | **104.2%** | **178.5%** | **21.59** | **131.5 MiB** | 0 | |

- Footprint: cold start **1,155 ms**, idle gateway memory **12.3 MiB**, stack image **161 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.17 |
| 1500 rps | 1,500 | 1,500.0 | 1.07 |
| 2500 rps | 2,500 | 2,500.1 | 0.92 |
| 3500 rps | 3,500 | 3,500 | 0.82 |
| 4500 rps | 4,500 | 4,500 | 0.80 |
| 5500 rps | 5,500 | 5,500 | 0.91 |
| 6500 rps | 6,500 | 6,500 | 1.10 |
| 7500 rps | 7,500 | 7,500.4 | 1.21 |

Highest level meeting the SLO per repetition: 7,500; median **7,500 req/s**.

