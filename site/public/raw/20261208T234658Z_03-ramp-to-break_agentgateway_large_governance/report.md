# 03-ramp-to-break.js – agentgateway – profile large – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.56 | 0.82 | 0.92 | 0.87 | – | – | 36.2% | 50.6% | 10.73 | 47.3 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.57 | 0.84 | 0.99 | 0.94 | – | – | 41.1% | 56.2% | 9.67 | 44.6 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.56 | 0.82 | 0.92 | 0.87 | – | – | 35.9% | 50.1% | 10.85 | 44.8 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.56** | **0.82** | **0.92** | **0.87** | **–** | **–** | **36.2%** | **50.6%** | **10.73** | **44.8 MiB** | 0 | |

- Footprint: cold start **936 ms**, idle gateway memory **14.3 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.14 |
| 200 rps | 200 | 200 | 1.04 |
| 300 rps | 300 | 300 | 0.91 |
| 400 rps | 400 | 400 | 0.89 |
| 500 rps | 500 | 500 | 0.87 |
| 600 rps | 600 | 600 | 0.87 |
| 700 rps | 700 | 700 | 0.86 |
| 800 rps | 800 | 800.0 | 0.86 |
| 900 rps | 900 | 900 | 0.89 |
| 1000 rps | 1,000 | 1,000.0 | 0.92 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

