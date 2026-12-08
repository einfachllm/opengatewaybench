# 04-agentic-payloads.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 135.9 | 138.5 | 141.6 | 141.4 | – | – | 18.1% | 20.2% | 2.47 | 259.2 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 135.9 | 138.6 | 142.5 | 142.2 | – | – | 18.7% | 20.7% | 2.42 | 261.9 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 135.8 | 138.5 | 141.6 | 141.4 | – | – | 18.2% | 20.9% | 2.39 | 253.5 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **135.9** | **138.5** | **141.6** | **141.4** | **–** | **–** | **18.2%** | **20.7%** | **2.42** | **259.2 MiB** | 0 | |

- Footprint: cold start **15,426 ms**, idle gateway memory **195.2 MiB**, stack image **257 MiB**

