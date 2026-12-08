# 02-chat-stream.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.94 | 1.15 | 2.16 | 1.85 | – | – | 13.0% | 13.0% | 15.39 | 16.3 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.92 | 1.13 | 2.06 | 1.64 | – | – | 12.4% | 12.4% | 16.07 | 16.2 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.94 | 1.15 | 2.16 | 1.66 | – | – | 13.1% | 13.1% | 15.33 | 16.4 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.94** | **1.15** | **2.16** | **1.66** | **–** | **–** | **13.0%** | **13.0%** | **15.39** | **16.3 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.61 ms / p99 1.66 ms**, **TPOT p50 0.02 ms / p99 0.03 ms**, clumped responses **0**
- Footprint: cold start **878 ms**, idle gateway memory **11.4 MiB**, stack image **39 MiB**

