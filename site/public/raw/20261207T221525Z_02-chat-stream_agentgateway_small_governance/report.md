# 02-chat-stream.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.00 | 1.25 | 2.11 | 1.65 | – | – | 19.3% | 31.8% | 6.29 | 17.4 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.98 | 1.23 | 2.16 | 1.76 | – | – | 18.8% | 31.1% | 6.44 | 17.6 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.99 | 1.25 | 2.28 | 1.77 | – | – | 19.1% | 31.5% | 6.34 | 17.9 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.99** | **1.25** | **2.16** | **1.76** | **–** | **–** | **19.1%** | **31.5%** | **6.34** | **17.6 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.63 ms / p99 1.76 ms**, **TPOT p50 0.02 ms / p99 0.03 ms**, clumped responses **0**
- Footprint: cold start **920 ms**, idle gateway memory **11.2 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

