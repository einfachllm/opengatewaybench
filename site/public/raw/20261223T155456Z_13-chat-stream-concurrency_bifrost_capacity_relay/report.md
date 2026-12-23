# 13-chat-stream-concurrency.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 921.6 | 921.6 | 0.00% | 3,058.0 | 5,263.8 | 5,675.7 | 3,839.4 | – | – | 328.0% | 328.0% | 2.81 | 3,133.4 MiB | 0 | n/a (ramp) |
| r2 | 923.2 | 923.2 | 0.00% | 3,052.4 | 5,264.8 | 5,671.3 | 3,850.6 | – | – | 329.2% | 329.2% | 2.80 | 3,409.9 MiB | 0 | n/a (ramp) |
| **median** | **922.4** | **922.4** | **0.00%** | **3,055.2** | **5,264.3** | **5,673.5** | **3,845.0** | **–** | **–** | **328.6%** | **328.6%** | **2.81** | **3,271.7 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 1,098.1 ms / p99 3,845.0 ms**, **TPOT p50 20.81 ms / p99 27.00 ms**, clumped responses **9.00**
- Footprint: cold start **7,464 ms**, idle gateway memory **220.4 MiB**, stack image **116 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 207.8 | 2,465.8 |
| 1000 streams | 1,000 | 405.1 | 2,467.8 |
| 2000 streams | 2,000 | 805.5 | 2,606.2 |
| 3000 streams | 3,000 | 1,149.4 | 2,773.6 |
| 4000 streams | 4,000 | 1,274.0 | 3,961.6 |
| 5000 streams | 5,000 | 1,257.1 | 4,954.7 |
| 6500 streams | 6,500 | 1,256 | 6,151.4 |

Highest level meeting the SLO per repetition: 3,000, 3,000; median **3,000 VUs**.

