# 02-chat-stream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.75 | 4.18 | 7.35 | 6.22 | – | – | 31.7% | 31.7% | 6.32 | 184.4 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.76 | 4.26 | 7.58 | 6.64 | – | – | 30.8% | 30.8% | 6.50 | 189.6 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.75 | 4.21 | 7.58 | 6.45 | – | – | 30.8% | 30.8% | 6.50 | 212.5 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.75** | **4.21** | **7.58** | **6.45** | **–** | **–** | **30.8%** | **30.8%** | **6.50** | **189.6 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.39 ms / p99 6.45 ms**, **TPOT p50 0.02 ms / p99 0.13 ms**, clumped responses **0**
- Footprint: cold start **13,852 ms**, idle gateway memory **224.2 MiB**, stack image **113 MiB**

