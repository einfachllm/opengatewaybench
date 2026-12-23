# 17-messages-stream-concurrency.js – kong – profile capacity – 2 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:f39e2df1b00f…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,257.9 | 1,257.9 | 0.00% | 2,451.8 | 2,501.1 | 2,513.1 | 352.7 | – | – | 198.3% | 198.3% | 6.34 | 904.1 MiB | 0 | n/a (ramp) |
| r2 | 1,257.3 | 1,256.9 | 0.03% | 2,452.1 | 2,505.7 | 2,519.0 | 353.7 | – | – | 203.5% | 203.5% | 6.18 | 901.8 MiB | 0 | n/a (ramp) |
| **median** | **1,257.6** | **1,257.4** | **0.02%** | **2,451.9** | **2,503.4** | **2,516.0** | **353.2** | **–** | **–** | **200.9%** | **200.9%** | **6.26** | **903.0 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 302.8 ms / p99 353.2 ms**, **TPOT p50 21.04 ms / p99 21.42 ms**, clumped responses **0**
- Footprint: cold start **1,561 ms**, idle gateway memory **309.8 MiB**, stack image **114 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200 | 2,454.5 |
| 1000 streams | 1,000 | 405.3 | 2,451.2 |
| 2000 streams | 2,000 | 815.9 | 2,460.8 |
| 3000 streams | 3,000 | 1,220.2 | 2,466.5 |
| 4000 streams | 4,000 | 1,624.6 | 2,469.2 |
| 5000 streams | 5,000 | 2,044.2 | 2,482.2 |
| 6500 streams | 6,500 | 2,610.9 | 2,522.4 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

