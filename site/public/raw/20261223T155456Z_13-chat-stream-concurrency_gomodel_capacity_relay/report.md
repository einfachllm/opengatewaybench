# 13-chat-stream-concurrency.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,251.3 | 1,251.3 | 0.00% | 2,455.8 | 2,537.4 | 2,559.5 | 390.1 | – | – | 213.6% | 213.6% | 5.86 | 1,300.5 MiB | 0 | n/a (ramp) |
| r2 | 1,250.6 | 1,250.6 | 0.00% | 2,457.5 | 2,544.1 | 2,565.5 | 384.6 | – | – | 219.0% | 219.0% | 5.71 | 1,294.3 MiB | 0 | n/a (ramp) |
| **median** | **1,250.9** | **1,250.9** | **0.00%** | **2,456.6** | **2,540.8** | **2,562.5** | **387.4** | **–** | **–** | **216.3%** | **216.3%** | **5.79** | **1,297.4 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 305.0 ms / p99 387.4 ms**, **TPOT p50 21.49 ms / p99 22.03 ms**, clumped responses **0**
- Footprint: cold start **897 ms**, idle gateway memory **10.1 MiB**, stack image **18 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 207.7 | 2,454.1 |
| 1000 streams | 1,000 | 405.1 | 2,453.8 |
| 2000 streams | 2,000 | 827.0 | 2,462.0 |
| 3000 streams | 3,000 | 1,219.4 | 2,469.2 |
| 4000 streams | 4,000 | 1,625.8 | 2,491.1 |
| 5000 streams | 5,000 | 2,036.4 | 2,511.3 |
| 6500 streams | 6,500 | 2,572.7 | 2,580.6 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

