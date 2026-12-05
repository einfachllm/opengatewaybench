# 01-chat-nonstream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.05 | 2.41 | 7.60 | 7.55 | – | – | 20.3% | 25.1% | 7.95 | 250.1 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.04 | 2.42 | 9.50 | 9.39 | – | – | 20.3% | 25.9% | 7.72 | 270.4 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.05 | 2.48 | 8.09 | 8.05 | – | – | 20.0% | 25.5% | 7.85 | 255.2 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.05** | **2.42** | **8.09** | **8.05** | **–** | **–** | **20.3%** | **25.5%** | **7.85** | **255.2 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.80 ms**, **Δp99 6.70 ms**
- Footprint: cold start **15,090 ms**, idle gateway memory **192.2 MiB**, stack image **257 MiB**

