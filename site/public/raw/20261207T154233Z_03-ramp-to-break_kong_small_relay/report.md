# 03-ramp-to-break.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.71 | 6.86 | 23.9 | 23.6 | – | – | 22.2% | 22.2% | 24.51 | 191.8 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.72 | 6.62 | 23.8 | 23.6 | – | – | 22.2% | 22.2% | 24.50 | 191.9 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.71 | 6.85 | 24.2 | 23.9 | – | – | 22.4% | 22.4% | 24.28 | 194.1 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.71** | **6.85** | **23.9** | **23.6** | **–** | **–** | **22.2%** | **22.2%** | **24.50** | **191.9 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.46 ms**, **Δp99 22.80 ms**
- Footprint: cold start **2,478 ms**, idle gateway memory **112.3 MiB**, stack image **114 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.88 |
| 200 rps | 200 | 200 | 2.20 |
| 300 rps | 300 | 300 | 2.93 |
| 400 rps | 400 | 400 | 4.16 |
| 500 rps | 500 | 500 | 6.78 |
| 600 rps | 600 | 600 | 10.1 |
| 700 rps | 700 | 700 | 15.4 |
| 800 rps | 800 | 800 | 25.0 |
| 900 rps | 900 | 900 | 26.6 |
| 1000 rps | 1,000 | 1,000.1 | 41.5 |

Highest level meeting the SLO per repetition: 800, 700, 900; median **800 req/s**.

