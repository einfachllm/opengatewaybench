# 11-responses-stream.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.07 | 1.30 | 2.32 | 1.69 | – | – | 20.8% | 32.6% | 6.13 | 17.7 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.10 | 1.32 | 2.59 | 1.81 | – | – | 21.4% | 33.7% | 5.93 | 17.7 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.06 | 1.30 | 2.50 | 1.79 | – | – | 20.7% | 32.5% | 6.15 | 17.8 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.07** | **1.30** | **2.50** | **1.79** | **–** | **–** | **20.8%** | **32.6%** | **6.13** | **17.7 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.62 ms / p99 1.79 ms**, **TPOT p50 0.02 ms / p99 0.03 ms**, clumped responses **0**
- Footprint: cold start **912 ms**, idle gateway memory **11.2 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

