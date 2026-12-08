# 03-ramp-to-break.js – bifrost – profile capacity – 1 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3,853.8 | 3,853.8 | 0.00% | 0.43 | 1.40 | 4.51 | 3.67 | – | – | 142.4% | 142.4% | 27.07 | 975.9 MiB | 0 | pass |
| **median** | **3,853.8** | **3,853.8** | **0.00%** | **0.43** | **1.40** | **4.51** | **3.67** | **–** | **–** | **142.4%** | **142.4%** | **27.07** | **975.9 MiB** | 0 | |

- Footprint: cold start **6,587 ms**, idle gateway memory **202.2 MiB**, stack image **113 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.37 |
| 1500 rps | 1,500 | 1,500 | 1.08 |
| 2500 rps | 2,500 | 2,499.9 | 0.92 |
| 3500 rps | 3,500 | 3,500.1 | 0.87 |
| 4500 rps | 4,500 | 4,500 | 1.16 |
| 5500 rps | 5,500 | 5,500 | 2.52 |
| 6500 rps | 6,500 | 6,500 | 4.67 |
| 7500 rps | 7,500 | 7,501.1 | 7.52 |

Highest level meeting the SLO per repetition: 7,500; median **7,500 req/s**.

