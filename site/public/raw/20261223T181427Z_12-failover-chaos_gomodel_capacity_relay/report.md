# 12-failover-chaos.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500.0 | 500.0 | 0.00% | 21.7 | 22.5 | 22.8 | 22.8 | – | – | 28.8% | 28.8% | 17.35 | 45.6 MiB | 0 | pass |
| r2 | 500 | 500 | 0.00% | 21.7 | 22.5 | 22.9 | 22.9 | – | – | 25.5% | 25.5% | 19.60 | 45.5 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.00%** | **21.7** | **22.5** | **22.9** | **22.8** | **–** | **–** | **27.2%** | **27.2%** | **18.47** | **45.5 MiB** | 0.00 | |

- Footprint: cold start **902 ms**, idle gateway memory **10.1 MiB**, stack image **18 MiB**
- Failover upstream amplification: **1.20x**

