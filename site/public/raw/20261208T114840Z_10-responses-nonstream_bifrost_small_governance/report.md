# 10-responses-nonstream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.11 | 2.59 | 8.13 | 8.08 | – | – | 21.4% | 27.5% | 7.26 | 264.4 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.09 | 2.55 | 8.05 | 8.00 | – | – | 20.6% | 24.7% | 8.10 | 263.4 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.11 | 2.62 | 8.63 | 8.57 | – | – | 22.0% | 29.0% | 6.91 | 278.7 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.11** | **2.59** | **8.13** | **8.08** | **–** | **–** | **21.4%** | **27.5%** | **7.26** | **264.4 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.84 ms**, **Δp99 6.66 ms**
- Footprint: cold start **15,148 ms**, idle gateway memory **198.5 MiB**, stack image **257 MiB**

