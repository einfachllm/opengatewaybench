# 13-chat-stream-concurrency.js – new-api – profile capacity – 2 repetition(s)

Target: new-api v1.0.0-rc.53 (calciumion/new-api@sha256:23e75ce025da…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 769.1 | 769.1 | 0.00% | 2,801.1 | 4,778.6 | 5,667.5 | 2,681.8 | – | – | 233.3% | 367.5% | 2.09 | 1,075.2 MiB | 0 | n/a (ramp) |
| r2 | 854.6 | 854.6 | 0.00% | 3,240.2 | 6,492.8 | 8,197.2 | 4,627.3 | – | – | 242.6% | 383.9% | 2.23 | 1,191.9 MiB | 0 | n/a (ramp) |
| **median** | **811.9** | **811.9** | **0.00%** | **3,020.7** | **5,635.7** | **6,932.4** | **3,654.6** | **–** | **–** | **238.0%** | **375.7%** | **2.16** | **1,133.6 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 661.9 ms / p99 3,654.6 ms**, **TPOT p50 22.63 ms / p99 42.28 ms**, clumped responses **0**
- Footprint: cold start **1,435 ms**, idle gateway memory **67.4 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.95%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 208.4 | 2,610.2 |
| 1000 streams | 1,000 | 419.9 | 2,456.2 |
| 2000 streams | 2,000 | 806.8 | 2,607.9 |
| 3000 streams | 3,000 | 1,125.8 | 3,047.4 |
| 4000 streams | 4,000 | 1,140.9 | 4,786.0 |
| 5000 streams | 5,000 | 1,029.1 | 7,003.6 |

Highest level meeting the SLO per repetition: 2,000, 3,000; median **2,500 VUs**.

