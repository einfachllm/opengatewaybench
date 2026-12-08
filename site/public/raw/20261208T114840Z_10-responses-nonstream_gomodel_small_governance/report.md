# 10-responses-nonstream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.79 | 1.11 | 2.11 | 2.08 | – | – | 14.9% | 26.0% | 7.68 | 30.0 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.79 | 1.13 | 2.17 | 2.13 | – | – | 15.1% | 26.9% | 7.43 | 27.5 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.80 | 1.15 | 2.20 | 2.15 | – | – | 14.8% | 26.2% | 7.63 | 28.9 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.79** | **1.13** | **2.17** | **2.13** | **–** | **–** | **14.9%** | **26.2%** | **7.63** | **28.9 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.53 ms**, **Δp99 0.69 ms**
- Footprint: cold start **1,131 ms**, idle gateway memory **11.3 MiB**, stack image **161 MiB**

