# 03-ramp-to-break.js – bifrost – profile large – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.97 | 1.25 | 1.83 | 1.76 | – | – | 68.4% | 76.8% | 7.08 | 509.7 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.98 | 1.28 | 2.06 | 1.99 | – | – | 69.8% | 78.7% | 6.91 | 520.8 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.97 | 1.25 | 1.85 | 1.78 | – | – | 70.1% | 78.9% | 6.89 | 505 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.97** | **1.25** | **1.85** | **1.78** | **–** | **–** | **69.8%** | **78.7%** | **6.91** | **509.7 MiB** | 0 | |

- Footprint: cold start **12,499 ms**, idle gateway memory **177.2 MiB**, stack image **257 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.70 |
| 200 rps | 200 | 200 | 1.74 |
| 300 rps | 300 | 300 | 1.71 |
| 400 rps | 400 | 400 | 1.83 |
| 500 rps | 500 | 500 | 2.15 |
| 600 rps | 600 | 600 | 2.38 |
| 700 rps | 700 | 700 | 1.80 |
| 800 rps | 800 | 800 | 1.75 |
| 900 rps | 900 | 900 | 1.57 |
| 1000 rps | 1,000 | 1,000.0 | 1.77 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

