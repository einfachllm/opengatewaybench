# 13-chat-stream-concurrency.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,249.7 | 1,249.7 | 0.00% | 2,459.6 | 2,548.4 | 2,629.2 | 442.9 | – | – | 227.8% | 249.5% | 5.01 | 1,416.2 MiB | 0 | n/a (ramp) |
| r2 | 1,244.5 | 1,244.5 | 0.00% | 2,458.7 | 2,540.7 | 2,619.7 | 448.8 | – | – | 232.7% | 256.9% | 4.85 | 1,400.8 MiB | 0 | n/a (ramp) |
| **median** | **1,247.1** | **1,247.1** | **0.00%** | **2,459.2** | **2,544.6** | **2,624.4** | **445.8** | **–** | **–** | **230.3%** | **253.2%** | **4.93** | **1,408.5 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 307.2 ms / p99 445.8 ms**, **TPOT p50 21.47 ms / p99 22.15 ms**, clumped responses **0**
- Footprint: cold start **1,254 ms**, idle gateway memory **10.9 MiB**, stack image **162 MiB**
- Usage accounting token loss vs fake-llm ground truth: **1.28%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 202.2 | 2,451.9 |
| 1000 streams | 1,000 | 405.1 | 2,454.5 |
| 2000 streams | 2,000 | 813.9 | 2,462.8 |
| 3000 streams | 3,000 | 1,219.0 | 2,479.3 |
| 4000 streams | 4,000 | 1,623.8 | 2,498.5 |
| 5000 streams | 5,000 | 2,025.5 | 2,528.1 |
| 6500 streams | 6,500 | 2,551.7 | 2,666.3 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

