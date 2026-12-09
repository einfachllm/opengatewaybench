# 03-ramp-to-break.js – portkey – profile large – 3 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 534.4 | 533.2 | 0.23% | 1.43 | 736.5 | 801.5 | 801.5 | – | – | 73.6% | 73.6% | 7.26 | 125.8 MiB | 6,434 | pass |
| r2 | 534.2 | 532.8 | 0.26% | 1.45 | 772.1 | 825.2 | 825.2 | – | – | 74.4% | 74.4% | 7.18 | 126.7 MiB | 6,568 | pass |
| r3 | 529.8 | 525.4 | 0.84% | 1.47 | 941.7 | 1,007.2 | 1,007.2 | – | – | 77.3% | 77.3% | 6.86 | 138 MiB | 9,622 | pass |
| **median** | **534.2** | **532.8** | **0.26%** | **1.45** | **772.1** | **825.2** | **825.2** | **–** | **–** | **74.4%** | **74.4%** | **7.18** | **126.7 MiB** | 6,568 | |

- Footprint: cold start **1,102 ms**, idle gateway memory **23.6 MiB**, stack image **60 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 3.39 |
| 200 rps | 200 | 200 | 3.19 |
| 300 rps | 300 | 300 | 3.40 |
| 400 rps | 400 | 400 | 4.60 |
| 500 rps | 500 | 500 | 6.13 |
| 600 rps | 600 | 600 | 8.15 |
| 700 rps | 700 | 700 | 9.87 |
| 800 rps | 800 | 800 | 12.2 |
| 900 rps | 900 | 896.4 | 602.6 |
| 1000 rps | 1,000 | 901.1 | 17,969.4 |

Highest level meeting the SLO per repetition: 900, 800, 800; median **800 req/s**.

