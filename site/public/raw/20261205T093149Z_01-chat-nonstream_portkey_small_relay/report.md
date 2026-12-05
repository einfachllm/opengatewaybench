# 01-chat-nonstream.js – portkey – profile small – 3 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.44 | 4.22 | 12.1 | 12.0 | – | – | 30.2% | 30.2% | 6.63 | 39.5 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.41 | 3.82 | 11.2 | 11.2 | – | – | 29.0% | 29.0% | 6.90 | 39.4 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.41 | 3.72 | 11.3 | 11.3 | – | – | 29.1% | 29.1% | 6.86 | 39.5 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.41** | **3.82** | **11.3** | **11.3** | **–** | **–** | **29.1%** | **29.1%** | **6.86** | **39.5 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 1.17 ms**, **Δp99 10.11 ms**
- Footprint: cold start **1,101 ms**, idle gateway memory **22.4 MiB**, stack image **60 MiB**

