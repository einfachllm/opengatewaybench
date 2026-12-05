# 01-chat-nonstream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.98 | 1.64 | 3.01 | 2.96 | – | – | 15.2% | 15.2% | 13.19 | 265.1 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.98 | 1.64 | 3.09 | 3.05 | – | – | 15.7% | 15.7% | 12.77 | 272 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.98 | 1.63 | 2.96 | 2.91 | – | – | 15.4% | 15.4% | 13.02 | 264.5 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.98** | **1.64** | **3.01** | **2.96** | **–** | **–** | **15.4%** | **15.4%** | **13.02** | **265.1 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.73 ms**, **Δp99 1.78 ms**
- Footprint: cold start **14,270 ms**, idle gateway memory **214.7 MiB**, stack image **113 MiB**

