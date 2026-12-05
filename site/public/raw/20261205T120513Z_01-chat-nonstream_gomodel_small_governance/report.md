# 01-chat-nonstream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.79 | 1.14 | 2.04 | 1.99 | – | – | 12.3% | 19.4% | 10.34 | 27.0 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.80 | 1.10 | 2.05 | 2.01 | – | – | 12.0% | 18.5% | 10.81 | 26.1 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.78 | 1.09 | 2.12 | 2.09 | – | – | 12.2% | 17.6% | 11.33 | 26.2 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.79** | **1.10** | **2.05** | **2.01** | **–** | **–** | **12.2%** | **18.5%** | **10.81** | **26.2 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.54 ms**, **Δp99 0.66 ms**
- Footprint: cold start **1,144 ms**, idle gateway memory **11.7 MiB**, stack image **161 MiB**

