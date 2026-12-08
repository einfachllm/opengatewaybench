# 03-ramp-to-break.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.64 | 4.01 | 21.0 | 20.6 | – | – | 18.8% | 18.8% | 28.99 | 39.9 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.64 | 4.10 | 21.5 | 21.2 | – | – | 18.8% | 18.8% | 28.88 | 38.3 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.64 | 3.96 | 21.7 | 21.3 | – | – | 18.8% | 18.8% | 28.90 | 38.8 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.64** | **4.01** | **21.5** | **21.2** | **–** | **–** | **18.8%** | **18.8%** | **28.90** | **38.8 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.39 ms**, **Δp99 20.43 ms**
- Footprint: cold start **856 ms**, idle gateway memory **11.5 MiB**, stack image **39 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.66 |
| 200 rps | 200 | 200 | 1.66 |
| 300 rps | 300 | 300 | 2.07 |
| 400 rps | 400 | 400 | 2.97 |
| 500 rps | 500 | 500 | 4.49 |
| 600 rps | 600 | 600.0 | 8.29 |
| 700 rps | 700 | 700 | 14.4 |
| 800 rps | 800 | 800 | 21.6 |
| 900 rps | 900 | 900.0 | 23.7 |
| 1000 rps | 1,000 | 1,000.0 | 25.3 |

Highest level meeting the SLO per repetition: 1,000, 900, 900; median **900 req/s**.

