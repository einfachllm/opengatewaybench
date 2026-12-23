# 17-messages-stream-concurrency.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,051.1 | 1,051.1 | 0.00% | 2,694.2 | 4,320.9 | 5,069.2 | 3,029.4 | – | – | 303.5% | 303.5% | 3.46 | 2,639.9 MiB | 0 | n/a (ramp) |
| r2 | 909.9 | 909.9 | 0.00% | 2,617.5 | 3,327.5 | 4,083.1 | 1,952.5 | – | – | 290.4% | 290.4% | 3.13 | 2,174.0 MiB | 0 | n/a (ramp) |
| **median** | **980.5** | **980.5** | **0.00%** | **2,655.9** | **3,824.2** | **4,576.2** | **2,491.0** | **–** | **–** | **297.0%** | **297.0%** | **3.30** | **2,406.9 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 539.5 ms / p99 2,491.0 ms**, **TPOT p50 20.90 ms / p99 22.04 ms**, clumped responses **0**
- Footprint: cold start **7,232 ms**, idle gateway memory **193.6 MiB**, stack image **116 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 207.7 | 2,459.0 |
| 1000 streams | 1,000 | 405.6 | 2,451.6 |
| 2000 streams | 2,000 | 823.5 | 2,539.7 |
| 3000 streams | 3,000 | 1,162.4 | 3,137.9 |
| 4000 streams | 4,000 | 1,444.4 | 3,789.3 |
| 5000 streams | 5,000 | 1,559.8 | 4,484.5 |
| 6500 streams | 6,500 | 1,640.6 | 5,330.3 |

Highest level meeting the SLO per repetition: 3,000, 2,000; median **2,500 VUs**.

