# 04-agentic-payloads.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 134.1 | 135.1 | 136.3 | 136.1 | – | – | 7.04% | 12.0% | 4.18 | 33.0 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 134.1 | 135.1 | 136.2 | 136.0 | – | – | 7.08% | 12.5% | 3.99 | 34.8 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 134.2 | 135.1 | 136.5 | 136.2 | – | – | 6.97% | 12.1% | 4.13 | 33.4 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **134.1** | **135.1** | **136.3** | **136.1** | **–** | **–** | **7.04%** | **12.1%** | **4.13** | **33.4 MiB** | 0 | |

- Footprint: cold start **916 ms**, idle gateway memory **11.3 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

