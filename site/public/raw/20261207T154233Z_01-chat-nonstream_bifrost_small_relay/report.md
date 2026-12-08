# 01-chat-nonstream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.01 | 1.60 | 3.03 | 2.97 | – | – | 15.6% | 15.6% | 12.85 | 268 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.01 | 1.61 | 3.12 | 3.06 | – | – | 15.7% | 15.7% | 12.77 | 267.4 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.00 | 1.66 | 3.09 | 3.04 | – | – | 15.7% | 15.7% | 12.77 | 240.5 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.01** | **1.61** | **3.09** | **3.04** | **–** | **–** | **15.7%** | **15.7%** | **12.77** | **267.4 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.75 ms**, **Δp99 1.99 ms**
- Footprint: cold start **13,883 ms**, idle gateway memory **252.3 MiB**, stack image **113 MiB**

