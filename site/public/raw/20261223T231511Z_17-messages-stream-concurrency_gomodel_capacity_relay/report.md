# 17-messages-stream-concurrency.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,239.1 | 1,239.1 | 0.00% | 2,468.0 | 2,621.6 | 2,692.0 | 481.9 | – | – | 230.6% | 230.6% | 5.37 | 1,444.9 MiB | 0 | n/a (ramp) |
| r2 | 1,241.3 | 1,241.3 | 0.00% | 2,468.5 | 2,589.2 | 2,654.5 | 486.7 | – | – | 234.7% | 234.7% | 5.29 | 1,445.9 MiB | 0 | n/a (ramp) |
| **median** | **1,240.2** | **1,240.2** | **0.00%** | **2,468.2** | **2,605.4** | **2,673.2** | **484.3** | **–** | **–** | **232.7%** | **232.7%** | **5.33** | **1,445.4 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 314.2 ms / p99 484.3 ms**, **TPOT p50 21.08 ms / p99 22.14 ms**, clumped responses **0**
- Footprint: cold start **917 ms**, idle gateway memory **10.3 MiB**, stack image **18 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200.1 | 2,456.9 |
| 1000 streams | 1,000 | 405.2 | 2,453.1 |
| 2000 streams | 2,000 | 818.2 | 2,466.2 |
| 3000 streams | 3,000 | 1,220.0 | 2,480.7 |
| 4000 streams | 4,000 | 1,626.5 | 2,507.0 |
| 5000 streams | 5,000 | 2,005.7 | 2,576.0 |
| 6500 streams | 6,500 | 2,516.3 | 2,703.9 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

