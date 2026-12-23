# 17-messages-stream-concurrency.js – portkey – profile capacity – 2 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 429.9 | 420.5 | 2.19% | 2,667.5 | 3,418.5 | 18,614.9 | 16,654.1 | – | – | 126.1% | 126.1% | 3.41 | 740.7 MiB | 0 | n/a (ramp) |
| r2 | 409.5 | 399.0 | 2.58% | 2,671.7 | 3,649.6 | 26,432.6 | 26,141.7 | – | – | 124.3% | 124.3% | 3.29 | 792.5 MiB | 0 | n/a (ramp) |
| **median** | **419.7** | **409.7** | **2.38%** | **2,669.6** | **3,534.1** | **22,523.7** | **21,397.9** | **–** | **–** | **125.2%** | **125.2%** | **3.35** | **766.6 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 1,184.2 ms / p99 16,516.4 ms**, **TPOT p50 15.88 ms / p99 21.61 ms**, clumped responses **1,654.5**
- Footprint: cold start **904 ms**, idle gateway memory **23.3 MiB**, stack image **60 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 199.9 | 2,561.3 |
| 1000 streams | 1,000 | 366.3 | 2,704.0 |
| 2000 streams | 2,000 | 422.4 | 3,438.5 |
| 3000 streams | 3,000 | 548.7 | 4,588.1 |
| 4000 streams | 4,000 | 513.8 | 4,741.7 |

Highest level meeting the SLO per repetition: 1,000, 1,000; median **1,000 VUs**.

