# 04-agentic-payloads.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 135.0 | 136.9 | 138.6 | 138.4 | – | – | 12.8% | 16.2% | 3.09 | 31.8 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 135.0 | 137.0 | 138.4 | 138.1 | – | – | 12.9% | 16.1% | 3.11 | 32.4 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 135.0 | 136.8 | 138.5 | 138.2 | – | – | 12.7% | 15.8% | 3.16 | 32.2 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **135.0** | **136.9** | **138.5** | **138.2** | **–** | **–** | **12.8%** | **16.1%** | **3.11** | **32.2 MiB** | 0 | |

- Footprint: cold start **1,129 ms**, idle gateway memory **11.0 MiB**, stack image **161 MiB**

