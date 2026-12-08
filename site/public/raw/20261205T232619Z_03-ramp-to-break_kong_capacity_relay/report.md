# 03-ramp-to-break.js – kong – profile capacity – 1 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3,853.8 | 3,853.8 | 0.00% | 0.31 | 2.73 | 17.5 | 17.5 | – | – | 46.5% | 46.5% | 82.79 | 202.4 MiB | 0 | pass |
| **median** | **3,853.8** | **3,853.8** | **0.00%** | **0.31** | **2.73** | **17.5** | **17.5** | **–** | **–** | **46.5%** | **46.5%** | **82.79** | **202.4 MiB** | 0 | |

- Footprint: cold start **1,511 ms**, idle gateway memory **112.5 MiB**, stack image **114 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.33 |
| 1500 rps | 1,500 | 1,500 | 1.26 |
| 2500 rps | 2,500 | 2,500 | 1.50 |
| 3500 rps | 3,500 | 3,500 | 1.53 |
| 4500 rps | 4,500 | 4,499.9 | 3.01 |
| 5500 rps | 5,500 | 5,500 | 7.79 |
| 6500 rps | 6,500 | 6,500.1 | 16.6 |
| 7500 rps | 7,500 | 7,500.1 | 24.5 |

Highest level meeting the SLO per repetition: 7,500; median **7,500 req/s**.

