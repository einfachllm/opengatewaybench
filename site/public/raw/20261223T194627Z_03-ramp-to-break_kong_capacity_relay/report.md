# 03-ramp-to-break.js – kong – profile capacity – 2 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:f39e2df1b00f…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 6,980.6 | 6,980.5 | 0.00% | 0.77 | 231.3 | 1,108.6 | 1,108.5 | – | – | 92.3% | 92.3% | 75.65 | 657.9 MiB | 5,847 | n/a (ramp) |
| r2 | 6,966.1 | 6,966.1 | 0.00% | 0.80 | 185.8 | 1,018.2 | 1,018.0 | – | – | 87.1% | 87.1% | 79.99 | 656.7 MiB | 8,162 | n/a (ramp) |
| **median** | **6,973.3** | **6,973.3** | **0.00%** | **0.79** | **208.5** | **1,063.4** | **1,063.3** | **–** | **–** | **89.7%** | **89.7%** | **77.82** | **657.3 MiB** | 7,004.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.40 ms**, **Δp99 1,062.58 ms**
- Footprint: cold start **1,520 ms**, idle gateway memory **309.1 MiB**, stack image **114 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.96 |
| 1000 rps | 1,000 | 1,000.0 | 1.93 |
| 2000 rps | 2,000 | 2,000.0 | 1.85 |
| 3500 rps | 3,500 | 3,500.0 | 1.71 |
| 5000 rps | 5,000 | 5,000.0 | 4.19 |
| 7500 rps | 7,500 | 7,500.0 | 22.7 |
| 10000 rps | 10,000 | 9,999.9 | 37.1 |
| 15000 rps | 15,000 | 14,982.2 | 508.6 |
| 20000 rps | 20,000 | 19,629.8 | 1,309.8 |

Highest level meeting the SLO per repetition: 7,500, 7,500; median **7,500 req/s**.

