# 11-responses-stream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 2.31 | 8.49 | 21.3 | 19.9 | – | – | 48.8% | 54.2% | 3.69 | 250.4 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 2.33 | 9.09 | 24.6 | 23.0 | – | – | 47.5% | 53.8% | 3.72 | 260.3 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 2.30 | 9.09 | 24.8 | 23.4 | – | – | 48.1% | 52.0% | 3.85 | 251 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **2.31** | **9.09** | **24.6** | **23.0** | **–** | **–** | **48.1%** | **53.8%** | **3.72** | **251 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.74 ms / p99 23.0 ms**, **TPOT p50 0.03 ms / p99 0.14 ms**, clumped responses **0**
- Footprint: cold start **15,491 ms**, idle gateway memory **185.3 MiB**, stack image **257 MiB**

