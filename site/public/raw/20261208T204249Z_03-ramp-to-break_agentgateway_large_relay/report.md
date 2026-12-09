# 03-ramp-to-break.js – agentgateway – profile large – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.55 | 0.83 | 1.17 | 1.12 | – | – | 21.4% | 21.4% | 25.38 | 42.6 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.55 | 0.83 | 1.28 | 1.23 | – | – | 21.5% | 21.5% | 25.28 | 43.1 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.55 | 0.81 | 0.91 | 0.86 | – | – | 22.3% | 22.3% | 24.39 | 45.2 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.55** | **0.83** | **1.17** | **1.12** | **–** | **–** | **21.5%** | **21.5%** | **25.28** | **43.1 MiB** | 0 | |

- Footprint: cold start **859 ms**, idle gateway memory **12.8 MiB**, stack image **39 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.62 |
| 200 rps | 200 | 200 | 1.52 |
| 300 rps | 300 | 300 | 1.41 |
| 400 rps | 400 | 400.0 | 1.21 |
| 500 rps | 500 | 500 | 0.98 |
| 600 rps | 600 | 600 | 0.88 |
| 700 rps | 700 | 700 | 0.89 |
| 800 rps | 800 | 800 | 0.90 |
| 900 rps | 900 | 900 | 0.92 |
| 1000 rps | 1,000 | 1,000.0 | 0.92 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

