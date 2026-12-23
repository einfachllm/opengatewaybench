# 13-chat-stream-concurrency.js – kong – profile capacity – 2 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:f39e2df1b00f…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,253.9 | 1,253.9 | 0.00% | 2,453.7 | 2,513.6 | 2,524.8 | 356.3 | – | – | 197.0% | 197.0% | 6.37 | 906.9 MiB | 0 | n/a (ramp) |
| r2 | 1,251.6 | 1,251.6 | 0.00% | 2,453.0 | 2,532.2 | 2,668.4 | 357.6 | – | – | 199.5% | 199.5% | 6.27 | 909.1 MiB | 0 | n/a (ramp) |
| **median** | **1,252.7** | **1,252.7** | **0.00%** | **2,453.4** | **2,522.9** | **2,596.6** | **356.9** | **–** | **–** | **198.2%** | **198.2%** | **6.32** | **908 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 302.7 ms / p99 356.9 ms**, **TPOT p50 21.48 ms / p99 22.81 ms**, clumped responses **0**
- Footprint: cold start **1,508 ms**, idle gateway memory **311.4 MiB**, stack image **114 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200 | 2,453.8 |
| 1000 streams | 1,000 | 405.3 | 2,450.4 |
| 2000 streams | 2,000 | 814.1 | 2,461.0 |
| 3000 streams | 3,000 | 1,220.2 | 2,466.6 |
| 4000 streams | 4,000 | 1,626.0 | 2,472.8 |
| 5000 streams | 5,000 | 2,045.5 | 2,500.9 |
| 6500 streams | 6,500 | 2,580.8 | 2,541.6 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

