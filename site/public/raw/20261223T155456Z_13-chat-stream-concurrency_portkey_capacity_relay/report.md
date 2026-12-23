# 13-chat-stream-concurrency.js – portkey – profile capacity – 2 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 433.3 | 426.6 | 1.54% | 2,721.8 | 3,848.9 | 13,439.8 | 13,376.3 | – | – | 126.0% | 126.0% | 3.44 | 723.9 MiB | 0 | n/a (ramp) |
| r2 | 448.7 | 429.4 | 4.31% | 2,707.9 | 3,869.7 | 38,499.2 | 37,911.1 | – | – | 124.6% | 124.6% | 3.60 | 686.9 MiB | 0 | n/a (ramp) |
| **median** | **441.0** | **428.0** | **2.93%** | **2,714.8** | **3,859.3** | **25,969.5** | **25,643.7** | **–** | **–** | **125.3%** | **125.3%** | **3.52** | **705.4 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 1,364.0 ms / p99 20,119.0 ms**, **TPOT p50 14.27 ms / p99 22.82 ms**, clumped responses **3,130.5**
- Footprint: cold start **900 ms**, idle gateway memory **22.5 MiB**, stack image **60 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200.2 | 2,576.7 |
| 1000 streams | 1,000 | 369.4 | 2,779.9 |
| 2000 streams | 2,000 | 436.5 | 3,366.3 |
| 3000 streams | 3,000 | 585 | 3,235.6 |
| 4000 streams | 4,000 | 529.7 | 4,096.1 |

Highest level meeting the SLO per repetition: 1,000, 2,000; median **1,500 VUs**.

