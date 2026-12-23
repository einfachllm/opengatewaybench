# 17-messages-stream-concurrency.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,258.2 | 1,258.2 | 0.00% | 2,451.7 | 2,510.5 | 2,551.3 | 359.8 | – | – | 211.3% | 241.8% | 5.20 | 669 MiB | 0 | n/a (ramp) |
| r2 | 1,257.9 | 1,257.9 | 0.00% | 2,451.2 | 2,517.4 | 2,556.8 | 360.3 | – | – | 202.4% | 231.5% | 5.43 | 666.9 MiB | 0 | n/a (ramp) |
| **median** | **1,258.1** | **1,258.1** | **0.00%** | **2,451.5** | **2,514.0** | **2,554.0** | **360.0** | **–** | **–** | **206.8%** | **236.7%** | **5.32** | **668.0 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 302.5 ms / p99 360.0 ms**, **TPOT p50 21.06 ms / p99 21.88 ms**, clumped responses **0**
- Footprint: cold start **974 ms**, idle gateway memory **15.0 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 207.7 | 2,450.3 |
| 1000 streams | 1,000 | 409.7 | 2,449.2 |
| 2000 streams | 2,000 | 820.7 | 2,459.7 |
| 3000 streams | 3,000 | 1,219.7 | 2,468.4 |
| 4000 streams | 4,000 | 1,627.6 | 2,468.2 |
| 5000 streams | 5,000 | 2,050.2 | 2,471.5 |
| 6500 streams | 6,500 | 2,610.2 | 2,580.9 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

