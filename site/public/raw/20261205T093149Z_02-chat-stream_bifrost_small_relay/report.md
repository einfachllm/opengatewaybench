# 02-chat-stream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.73 | 4.24 | 7.36 | 6.36 | – | – | 30.5% | 30.5% | 6.55 | 220.9 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.74 | 4.13 | 7.36 | 6.18 | – | – | 31.4% | 31.4% | 6.37 | 221.7 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.72 | 4.18 | 7.58 | 6.48 | – | – | 31.3% | 31.3% | 6.38 | 216 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.73** | **4.18** | **7.36** | **6.36** | **–** | **–** | **31.3%** | **31.3%** | **6.38** | **220.9 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.38 ms / p99 6.36 ms**, **TPOT p50 0.02 ms / p99 0.12 ms**, clumped responses **0**
- Footprint: cold start **13,931 ms**, idle gateway memory **225.9 MiB**, stack image **113 MiB**

