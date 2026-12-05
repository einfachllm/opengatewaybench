# 08-messages-nonstream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.81 | 1.14 | 2.26 | 2.22 | – | – | 12.4% | 19.1% | 10.50 | 25.6 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.81 | 1.15 | 2.28 | 2.25 | – | – | 12.6% | 19.5% | 10.28 | 25.9 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.81 | 1.29 | 2.93 | 2.88 | – | – | 12.2% | 18.8% | 10.64 | 26.2 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.81** | **1.15** | **2.28** | **2.25** | **–** | **–** | **12.4%** | **19.1%** | **10.50** | **25.9 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.56 ms**, **Δp99 0.89 ms**
- Footprint: cold start **1,143 ms**, idle gateway memory **11.0 MiB**, stack image **161 MiB**

