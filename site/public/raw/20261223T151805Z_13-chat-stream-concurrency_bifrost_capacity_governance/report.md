# 13-chat-stream-concurrency.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 721.2 | 721.2 | 0.00% | 3,004.5 | 5,231.1 | 6,188.2 | 4,169.0 | – | – | 330.0% | 338.1% | 2.13 | 3,238.9 MiB | 0 | n/a (ramp) |
| r2 | 723.0 | 723.0 | 0.00% | 2,998.4 | 5,184.8 | 6,101.9 | 4,078.4 | – | – | 327.0% | 336.7% | 2.15 | 3,192.8 MiB | 0 | n/a (ramp) |
| **median** | **722.1** | **722.1** | **0.00%** | **3,001.5** | **5,207.9** | **6,145.0** | **4,123.7** | **–** | **–** | **328.5%** | **337.4%** | **2.14** | **3,215.9 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 961.1 ms / p99 4,123.7 ms**, **TPOT p50 21.08 ms / p99 35.88 ms**, clumped responses **351.5**
- Footprint: cold start **15,778 ms**, idle gateway memory **219.2 MiB**, stack image **259 MiB**
- Usage accounting token loss vs fake-llm ground truth: **44.52%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 208 | 2,469.4 |
| 1000 streams | 1,000 | 405.1 | 2,489.6 |
| 2000 streams | 2,000 | 800.9 | 2,775.6 |
| 3000 streams | 3,000 | 1,010.3 | 3,611.3 |
| 4000 streams | 4,000 | 1,034.6 | 5,949.7 |
| 5000 streams | 5,000 | 813.2 | 6,979.8 |

Highest level meeting the SLO per repetition: 2,000, 2,000; median **2,000 VUs**.

