# 02-chat-stream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.92 | 6.33 | 16.3 | 15.5 | – | – | 39.0% | 45.5% | 4.39 | 234.9 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.92 | 6.46 | 18.5 | 17.3 | – | – | 38.8% | 45.1% | 4.44 | 227 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.90 | 6.32 | 16.3 | 15.5 | – | – | 39.0% | 45.0% | 4.45 | 234.7 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.92** | **6.33** | **16.3** | **15.5** | **–** | **–** | **39.0%** | **45.1%** | **4.44** | **234.7 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.50 ms / p99 15.5 ms**, **TPOT p50 0.03 ms / p99 0.15 ms**, clumped responses **0**
- Footprint: cold start **15,029 ms**, idle gateway memory **196 MiB**, stack image **257 MiB**

