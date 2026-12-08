# 03-ramp-to-break.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.63 | 3.96 | 20.6 | 20.3 | – | – | 32.3% | 55.9% | 9.73 | 41.3 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.63 | 4.05 | 21.1 | 20.7 | – | – | 32.6% | 57.0% | 9.53 | 41.8 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.63 | 4.07 | 21.5 | 21.1 | – | – | 32.8% | 56.8% | 9.58 | 41.4 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.63** | **4.05** | **21.1** | **20.7** | **–** | **–** | **32.6%** | **56.8%** | **9.58** | **41.4 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.37 ms**, **Δp99 19.62 ms**
- Footprint: cold start **905 ms**, idle gateway memory **11.1 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.38 |
| 200 rps | 200 | 200 | 1.55 |
| 300 rps | 300 | 300 | 1.96 |
| 400 rps | 400 | 400 | 2.97 |
| 500 rps | 500 | 500 | 4.73 |
| 600 rps | 600 | 600 | 8.08 |
| 700 rps | 700 | 700.2 | 13.4 |
| 800 rps | 800 | 800 | 21.0 |
| 900 rps | 900 | 900 | 23.6 |
| 1000 rps | 1,000 | 1,000.0 | 24.7 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 900; median **1,000 req/s**.

