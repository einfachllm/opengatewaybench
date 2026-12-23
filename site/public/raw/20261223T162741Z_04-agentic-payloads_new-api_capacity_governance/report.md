# 04-agentic-payloads.js – new-api – profile capacity – 2 repetition(s)

Target: new-api v1.0.0-rc.53 (calciumion/new-api@sha256:23e75ce025da…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,014.4 | 1,014.4 | 0.00% | 1,529.1 | 3,807.0 | 4,895.9 | 4,895.8 | – | – | 124.3% | 290.3% | 3.49 | 1,040.4 MiB | 129,418 | n/a (ramp) |
| r2 | 1,015.4 | 1,015.4 | 0.00% | 1,490.1 | 3,812.3 | 4,910.2 | 4,910.2 | – | – | 123.4% | 290.0% | 3.50 | 1,038.3 MiB | 129,375 | n/a (ramp) |
| **median** | **1,014.9** | **1,014.9** | **0.00%** | **1,509.6** | **3,809.6** | **4,903.1** | **4,903.0** | **–** | **–** | **123.8%** | **290.1%** | **3.50** | **1,039.4 MiB** | 129,396.5 | |

- Footprint: cold start **1,490 ms**, idle gateway memory **67.5 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 3.23 |
| 1000 rps | 1,000 | 1,000 | 21.5 |
| 2000 rps | 2,000 | 1,341.9 | 4,808.0 |
| 3500 rps | 3,500 | 1,218.1 | 5,325.5 |
| 5000 rps | 5,000 | 1,097.9 | 5,193.9 |

Highest level meeting the SLO per repetition: 1,000, 1,000; median **1,000 req/s**.

