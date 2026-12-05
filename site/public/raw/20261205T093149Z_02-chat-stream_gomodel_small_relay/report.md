# 02-chat-stream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.80 | 1.13 | 2.06 | 1.97 | – | – | 11.0% | 11.0% | 18.15 | 22.6 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.81 | 1.15 | 2.22 | 2.07 | – | – | 11.0% | 11.0% | 18.16 | 22.2 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.80 | 1.15 | 2.22 | 2.12 | – | – | 11.2% | 11.2% | 17.92 | 22 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.80** | **1.15** | **2.22** | **2.07** | **–** | **–** | **11.0%** | **11.0%** | **18.15** | **22.2 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.70 ms / p99 2.07 ms**, **TPOT p50 0.01 ms / p99 0.01 ms**, clumped responses **0**
- Footprint: cold start **896 ms**, idle gateway memory **11.7 MiB**, stack image **18 MiB**

