# 01-chat-nonstream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.71 | 1.06 | 1.98 | 1.93 | – | – | 9.86% | 9.86% | 20.28 | 22.3 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.73 | 1.04 | 1.99 | 1.95 | – | – | 9.90% | 9.90% | 20.20 | 22.5 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.72 | 1.00 | 2.00 | 1.97 | – | – | 9.39% | 9.39% | 21.29 | 22.5 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.72** | **1.04** | **1.99** | **1.95** | **–** | **–** | **9.86%** | **9.86%** | **20.28** | **22.5 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.46 ms**, **Δp99 0.89 ms**
- Footprint: cold start **881 ms**, idle gateway memory **11.5 MiB**, stack image **18 MiB**

