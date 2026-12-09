# 03-ramp-to-break.js – bifrost – profile large – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.89 | 1.19 | 1.68 | 1.61 | – | – | 54.6% | 54.6% | 9.95 | 461.6 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.92 | 1.63 | 3.92 | 3.78 | – | – | 55.2% | 55.2% | 9.86 | 487.8 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.89 | 1.20 | 1.73 | 1.67 | – | – | 55.0% | 55.0% | 9.88 | 463 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.89** | **1.20** | **1.73** | **1.67** | **–** | **–** | **55.0%** | **55.0%** | **9.88** | **463 MiB** | 0 | |

- Footprint: cold start **11,229 ms**, idle gateway memory **201.1 MiB**, stack image **113 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 2.13 |
| 200 rps | 200 | 200 | 1.97 |
| 300 rps | 300 | 300 | 1.85 |
| 400 rps | 400 | 400 | 1.70 |
| 500 rps | 500 | 500 | 1.78 |
| 600 rps | 600 | 600 | 1.68 |
| 700 rps | 700 | 700 | 1.33 |
| 800 rps | 800 | 800 | 1.23 |
| 900 rps | 900 | 900 | 1.22 |
| 1000 rps | 1,000 | 1,000 | 1.21 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

