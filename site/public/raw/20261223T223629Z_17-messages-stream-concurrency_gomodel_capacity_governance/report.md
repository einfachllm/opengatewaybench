# 17-messages-stream-concurrency.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,238.9 | 1,238.9 | 0.00% | 2,477.3 | 2,616.6 | 2,681.9 | 504.1 | – | – | 240.0% | 258.4% | 4.79 | 1,515.5 MiB | 0 | n/a (ramp) |
| r2 | 1,240.2 | 1,240.2 | 0.00% | 2,475.9 | 2,617.6 | 2,674.1 | 505.8 | – | – | 249.0% | 268.6% | 4.62 | 1,500.2 MiB | 0 | n/a (ramp) |
| **median** | **1,239.6** | **1,239.6** | **0.00%** | **2,476.6** | **2,617.1** | **2,678.0** | **504.9** | **–** | **–** | **244.5%** | **263.5%** | **4.71** | **1,507.8 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 326.1 ms / p99 504.9 ms**, **TPOT p50 21.06 ms / p99 21.84 ms**, clumped responses **0**
- Footprint: cold start **1,257 ms**, idle gateway memory **10.7 MiB**, stack image **162 MiB**
- Usage accounting token loss vs fake-llm ground truth: **6.84%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 201.4 | 2,453.3 |
| 1000 streams | 1,000 | 405.1 | 2,452.7 |
| 2000 streams | 2,000 | 820.1 | 2,465.7 |
| 3000 streams | 3,000 | 1,220.4 | 2,490.2 |
| 4000 streams | 4,000 | 1,622.8 | 2,512.5 |
| 5000 streams | 5,000 | 2,004.1 | 2,583.8 |
| 6500 streams | 6,500 | 2,524.1 | 2,703.0 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

