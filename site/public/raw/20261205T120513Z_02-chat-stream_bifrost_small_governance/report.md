# 02-chat-stream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.88 | 6.30 | 14.3 | 13.4 | – | – | 38.3% | 44.0% | 4.54 | 244.2 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.90 | 6.44 | 18.7 | 17.7 | – | – | 38.4% | 43.4% | 4.60 | 214.2 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.90 | 6.59 | 18.5 | 17.1 | – | – | 39.6% | 43.4% | 4.61 | 239.2 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.90** | **6.44** | **18.5** | **17.1** | **–** | **–** | **38.4%** | **43.4%** | **4.60** | **239.2 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.49 ms / p99 17.1 ms**, **TPOT p50 0.03 ms / p99 0.15 ms**, clumped responses **0**
- Footprint: cold start **15,314 ms**, idle gateway memory **197.3 MiB**, stack image **257 MiB**

