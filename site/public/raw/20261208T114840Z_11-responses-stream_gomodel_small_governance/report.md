# 11-responses-stream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.01 | 1.52 | 2.62 | 2.17 | – | – | 19.9% | 30.5% | 6.56 | 28.9 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.04 | 1.51 | 2.73 | 2.36 | – | – | 20.2% | 31.3% | 6.38 | 28.6 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.04 | 1.47 | 2.76 | 2.33 | – | – | 19.9% | 30.5% | 6.55 | 29.0 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.04** | **1.51** | **2.73** | **2.33** | **–** | **–** | **19.9%** | **30.5%** | **6.55** | **28.9 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.76 ms / p99 2.33 ms**, **TPOT p50 0.01 ms / p99 0.02 ms**, clumped responses **0**
- Footprint: cold start **1,150 ms**, idle gateway memory **11.2 MiB**, stack image **161 MiB**

