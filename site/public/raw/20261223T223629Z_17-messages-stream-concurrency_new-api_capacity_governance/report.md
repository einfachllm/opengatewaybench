# 17-messages-stream-concurrency.js – new-api – profile capacity – 2 repetition(s)

Target: new-api v1.0.0-rc.53 (calciumion/new-api@sha256:23e75ce025da…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 745.2 | 745.2 | 0.00% | 2,858.9 | 5,087.7 | 6,107.0 | 2,992.6 | – | – | 248.6% | 383.7% | 1.94 | 1,032.2 MiB | 0 | n/a (ramp) |
| r2 | 746.6 | 746.6 | 0.00% | 2,823.8 | 5,056.1 | 6,068.5 | 2,976.5 | – | – | 242.9% | 375.0% | 1.99 | 1,041.4 MiB | 0 | n/a (ramp) |
| **median** | **745.9** | **745.9** | **0.00%** | **2,841.4** | **5,071.9** | **6,087.7** | **2,984.5** | **–** | **–** | **245.8%** | **379.4%** | **1.97** | **1,036.8 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 559.4 ms / p99 2,984.5 ms**, **TPOT p50 22.14 ms / p99 37.62 ms**, clumped responses **0**
- Footprint: cold start **1,410 ms**, idle gateway memory **67.8 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **2.76%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 209.8 | 2,604.3 |
| 1000 streams | 1,000 | 418.7 | 2,470.7 |
| 2000 streams | 2,000 | 806.9 | 2,603.2 |
| 3000 streams | 3,000 | 1,086.8 | 3,181.9 |
| 4000 streams | 4,000 | 1,089.5 | 5,222.8 |
| 5000 streams | 5,000 | 852.2 | 7,038.0 |

Highest level meeting the SLO per repetition: 2,000, 2,000; median **2,000 VUs**.

