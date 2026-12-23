# 17-messages-stream-concurrency.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 860.4 | 860.4 | 0.00% | 2,683.2 | 3,836.1 | 4,785.2 | 2,701.1 | – | – | 307.5% | 325.9% | 2.64 | 2,538.5 MiB | 0 | n/a (ramp) |
| r2 | 991.2 | 991.2 | 0.00% | 2,725.3 | 4,794.9 | 5,530.0 | 3,397.9 | – | – | 318.5% | 337.5% | 2.94 | 2,878.5 MiB | 0 | n/a (ramp) |
| **median** | **925.8** | **925.8** | **0.00%** | **2,704.3** | **4,315.5** | **5,157.6** | **3,049.5** | **–** | **–** | **313.0%** | **331.7%** | **2.79** | **2,708.5 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 583.3 ms / p99 3,049.5 ms**, **TPOT p50 20.83 ms / p99 22.19 ms**, clumped responses **0**
- Footprint: cold start **15,396 ms**, idle gateway memory **196.8 MiB**, stack image **259 MiB**
- Usage accounting token loss vs fake-llm ground truth: **1.24%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 205.6 | 2,469.2 |
| 1000 streams | 1,000 | 405.5 | 2,450.5 |
| 2000 streams | 2,000 | 812.4 | 2,582.9 |
| 3000 streams | 3,000 | 1,130.9 | 3,208.0 |
| 4000 streams | 4,000 | 1,430.6 | 3,825.3 |
| 5000 streams | 5,000 | 1,317.6 | 4,866.4 |

Highest level meeting the SLO per repetition: 2,000, 3,000; median **2,500 VUs**.

