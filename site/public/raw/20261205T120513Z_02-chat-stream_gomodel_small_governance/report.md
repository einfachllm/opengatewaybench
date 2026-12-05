# 02-chat-stream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.96 | 1.30 | 2.28 | 2.05 | – | – | 15.1% | 22.0% | 9.10 | 26.3 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.95 | 1.31 | 2.35 | 2.13 | – | – | 15.3% | 21.9% | 9.13 | 26.1 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.95 | 1.32 | 2.46 | 2.22 | – | – | 15.1% | 21.8% | 9.17 | 26.7 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.95** | **1.31** | **2.35** | **2.13** | **–** | **–** | **15.1%** | **21.9%** | **9.13** | **26.3 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.80 ms / p99 2.13 ms**, **TPOT p50 0.01 ms / p99 0.02 ms**, clumped responses **0**
- Footprint: cold start **1,134 ms**, idle gateway memory **11.0 MiB**, stack image **161 MiB**

