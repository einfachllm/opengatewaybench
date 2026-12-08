# 04-agentic-payloads.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 135.0 | 137.0 | 138.4 | 138.2 | – | – | 12.9% | 16.0% | 3.12 | 32.7 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 135.0 | 136.9 | 138.3 | 138.1 | – | – | 13.1% | 16.5% | 3.02 | 33.2 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 135.0 | 136.8 | 138.3 | 138.1 | – | – | 12.9% | 16.2% | 3.09 | 32.3 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **135.0** | **136.9** | **138.3** | **138.1** | **–** | **–** | **12.9%** | **16.2%** | **3.09** | **32.7 MiB** | 0 | |

- Footprint: cold start **1,142 ms**, idle gateway memory **11.4 MiB**, stack image **161 MiB**

