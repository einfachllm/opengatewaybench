# 12-failover-chaos.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500 | 500 | 0.00% | 21.8 | 22.5 | 22.9 | 22.8 | – | – | 34.2% | 45.1% | 11.10 | 47.2 MiB | 0 | pass |
| r2 | 500.0 | 500.0 | 0.00% | 21.8 | 22.6 | 22.9 | 22.9 | – | – | 34.6% | 45.9% | 10.89 | 46.8 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.00%** | **21.8** | **22.6** | **22.9** | **22.8** | **–** | **–** | **34.4%** | **45.5%** | **11.00** | **47.0 MiB** | 0.00 | |

- Footprint: cold start **1,266 ms**, idle gateway memory **11.1 MiB**, stack image **162 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**
- Failover upstream amplification: **1.20x**

