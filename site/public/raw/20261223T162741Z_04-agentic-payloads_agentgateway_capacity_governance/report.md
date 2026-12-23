# 04-agentic-payloads.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 4,044.3 | 4,044.3 | 0.00% | 0.84 | 1.35 | 2.06 | 1.92 | – | – | 155.4% | 209.1% | 19.34 | 309.3 MiB | 0 | n/a (ramp) |
| r2 | 4,044.0 | 4,044.0 | 0.00% | 0.84 | 1.34 | 1.94 | 1.79 | – | – | 158.2% | 209.9% | 19.27 | 322.8 MiB | 0 | n/a (ramp) |
| **median** | **4,044.1** | **4,044.1** | **0.00%** | **0.84** | **1.34** | **2.00** | **1.86** | **–** | **–** | **156.8%** | **209.5%** | **19.31** | **316.1 MiB** | 0.00 | |

- Footprint: cold start **923 ms**, idle gateway memory **14.2 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.81 |
| 1000 rps | 1,000 | 1,000 | 1.68 |
| 2000 rps | 2,000 | 2,000.0 | 1.47 |
| 3500 rps | 3,500 | 3,499.9 | 1.32 |
| 5000 rps | 5,000 | 4,999.9 | 1.64 |
| 7500 rps | 7,500 | 7,499.9 | 1.83 |
| 10000 rps | 10,000 | 10,000.4 | 2.67 |

Highest level meeting the SLO per repetition: 10,000, 10,000; median **10,000 req/s**.

