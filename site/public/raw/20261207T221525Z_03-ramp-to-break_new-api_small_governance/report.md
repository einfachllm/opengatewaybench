# 03-ramp-to-break.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 518.4 | 466.2 | 10.07% | 4.87 | 2,821.2 | 4,311.1 | 4,310.8 | – | – | 61.3% | 121.3% | 4.27 | 402.6 MiB | 17,627 | pass |
| r2 | 516.6 | 464.2 | 10.14% | 5.52 | 2,906.1 | 4,496.1 | 4,495.2 | – | – | 61.3% | 121.5% | 4.25 | 359.7 MiB | 18,883 | pass |
| r3 | 516.9 | 464.3 | 10.18% | 5.76 | 2,851.3 | 4,436.6 | 4,436.1 | – | – | 61.1% | 121.6% | 4.25 | 364.3 MiB | 18,647 | pass |
| **median** | **516.9** | **464.3** | **10.14%** | **5.52** | **2,851.3** | **4,436.6** | **4,436.1** | **–** | **–** | **61.3%** | **121.5%** | **4.25** | **364.3 MiB** | 18,647 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 5.25 ms**, **Δp99 4,435.17 ms**
- Footprint: cold start **1,337 ms**, idle gateway memory **60.6 MiB**, stack image **218 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 4.35 |
| 200 rps | 200 | 200 | 5.04 |
| 300 rps | 300 | 300 | 8.60 |
| 400 rps | 400 | 400 | 15.2 |
| 500 rps | 500 | 500 | 237.2 |
| 600 rps | 600 | 600 | 304.0 |
| 700 rps | 700 | 700 | 854.4 |
| 800 rps | 800 | 730.1 | 2,468.8 |
| 900 rps | 900 | 786.4 | 4,434.5 |
| 1000 rps | 1,000 | 880.8 | 5,980.5 |

Highest level meeting the SLO per repetition: 500, 400, 300; median **400 req/s**.

