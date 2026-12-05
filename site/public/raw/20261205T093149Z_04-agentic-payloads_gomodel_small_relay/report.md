# 04-agentic-payloads.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 134.8 | 136.7 | 138.3 | 138.1 | – | – | 11.7% | 11.7% | 4.28 | 28.6 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 134.9 | 136.9 | 138.5 | 138.3 | – | – | 11.8% | 11.8% | 4.26 | 28.0 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 134.9 | 136.9 | 138.5 | 138.3 | – | – | 12.1% | 12.1% | 4.14 | 27.8 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **134.9** | **136.9** | **138.5** | **138.3** | **–** | **–** | **11.8%** | **11.8%** | **4.26** | **28.0 MiB** | 0 | |

- Footprint: cold start **892 ms**, idle gateway memory **11.5 MiB**, stack image **18 MiB**

