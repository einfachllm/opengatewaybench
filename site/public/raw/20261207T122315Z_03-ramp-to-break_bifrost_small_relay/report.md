# 03-ramp-to-break.js – bifrost – profile small – 2 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.90 | 44.5 | 77.4 | 73.1 | – | – | 38.7% | 38.7% | 14.03 | 511.8 MiB | 0 | pass |
| r2 | 543.5 | 543.5 | 0.00% | 0.89 | 45.0 | 79.0 | 75.4 | – | – | 38.5% | 38.5% | 14.10 | 448.9 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.90** | **44.8** | **78.2** | **74.2** | **–** | **–** | **38.6%** | **38.6%** | **14.07** | **480.4 MiB** | 0.00 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.63 ms**, **Δp99 76.75 ms**
- Footprint: cold start **13,765 ms**, idle gateway memory **270.9 MiB**, stack image **113 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 3.20 |
| 200 rps | 200 | 200.0 | 3.78 |
| 300 rps | 300 | 300 | 7.55 |
| 400 rps | 400 | 400 | 9.76 |
| 500 rps | 500 | 500 | 13.1 |
| 600 rps | 600 | 600.1 | 18.1 |
| 700 rps | 700 | 700.0 | 37.5 |
| 800 rps | 800 | 800.0 | 41.8 |
| 900 rps | 900 | 900.0 | 83.8 |
| 1000 rps | 1,000 | 1,000.0 | 111.9 |

Highest level meeting the SLO per repetition: 600, 600; median **600 req/s**.

