# 04-agentic-payloads.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,876.2 | 1,876.2 | 0.00% | 16.7 | 2,272.3 | 8,490.5 | 8,490.4 | – | – | 292.2% | 292.2% | 6.42 | 3,221.5 MiB | 303,519 | n/a (ramp) |
| r2 | 2,011.4 | 2,011.4 | 0.00% | 122.6 | 1,969.1 | 6,980.8 | 6,980.7 | – | – | 287.4% | 287.4% | 7.00 | 3,502.1 MiB | 284,599 | n/a (ramp) |
| **median** | **1,943.8** | **1,943.8** | **0.00%** | **69.6** | **2,120.7** | **7,735.6** | **7,735.6** | **–** | **–** | **289.8%** | **289.8%** | **6.71** | **3,361.8 MiB** | 294,059 | |

- Footprint: cold start **1,073 ms**, idle gateway memory **10.6 MiB**, stack image **18 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 4.63 |
| 1000 rps | 1,000 | 1,000.0 | 4.42 |
| 2000 rps | 2,000 | 2,000 | 5.69 |
| 3500 rps | 3,500 | 3,500.1 | 27.8 |
| 5000 rps | 5,000 | 3,561.5 | 1,461.8 |
| 7500 rps | 7,500 | 2,521.6 | 6,387.3 |
| 10000 rps | 10,000 | 515.4 | 11,786.7 |

Highest level meeting the SLO per repetition: 3,500, 3,500; median **3,500 req/s**.

