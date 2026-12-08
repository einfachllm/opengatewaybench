# 01-chat-nonstream.js – gomodel – profile small – 3 repetition(s)

Target: GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.80 | 1.14 | 2.04 | 2.01 | – | – | 12.6% | 19.4% | 10.28 | 26.5 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.81 | 1.15 | 2.13 | 2.09 | – | – | 12.7% | 18.0% | 11.12 | 26.2 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.79 | 1.17 | 2.11 | 2.08 | – | – | 12.5% | 19.0% | 10.55 | 27 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.80** | **1.15** | **2.11** | **2.08** | **–** | **–** | **12.6%** | **19.0%** | **10.55** | **26.5 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.54 ms**, **Δp99 0.64 ms**
- Footprint: cold start **1,126 ms**, idle gateway memory **11.3 MiB**, stack image **161 MiB**

