# 03-ramp-to-break.js – kong – profile large – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.62 | 0.94 | 1.83 | 1.77 | – | – | 22.9% | 22.9% | 23.77 | 197.5 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.64 | 1.01 | 1.79 | 1.73 | – | – | 22.6% | 22.6% | 24.04 | 195.4 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.61 | 0.92 | 1.69 | 1.63 | – | – | 22.7% | 22.7% | 23.92 | 195 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.62** | **0.94** | **1.79** | **1.73** | **–** | **–** | **22.7%** | **22.7%** | **23.92** | **195.4 MiB** | 0 | |

- Footprint: cold start **2,060 ms**, idle gateway memory **115.4 MiB**, stack image **114 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.24 |
| 200 rps | 200 | 200 | 1.22 |
| 300 rps | 300 | 300 | 1.21 |
| 400 rps | 400 | 400 | 1.34 |
| 500 rps | 500 | 500 | 1.65 |
| 600 rps | 600 | 600 | 1.80 |
| 700 rps | 700 | 700 | 2.03 |
| 800 rps | 800 | 800 | 2.16 |
| 900 rps | 900 | 900 | 2.28 |
| 1000 rps | 1,000 | 1,000.0 | 1.94 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

