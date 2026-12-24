# 13-chat-stream-concurrency.js – baseline – profile capacity – 2 repetition(s)

Target: fake-llm direct baseline (no gateway). Gateway overhead from direct fake-llm baseline (no gateway).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,253.2 | 1,253.2 | 0.00% | 2,460.0 | 2,517.1 | 2,558.9 | 304.4 | – | – | –% | –% | – | – MiB | 0 | n/a (ramp) |
| r2 | 1,208.0 | 1,208.0 | 0.00% | 2,460.7 | 2,976.2 | 3,029.1 | 313.7 | – | – | –% | –% | – | – MiB | 0 | n/a (ramp) |
| **median** | **1,230.6** | **1,230.6** | **0.00%** | **2,460.4** | **2,746.6** | **2,794.0** | **309.1** | **–** | **–** | **–%** | **–%** | **–** | **– MiB** | 0.00 | |

- SSE streaming: **TTFT p50 301.4 ms / p99 309.1 ms**, **TPOT p50 21.59 ms / p99 24.90 ms**, clumped responses **0**
- Footprint: cold start **2,744 ms**, idle gateway memory **– MiB**, stack image **– MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200 | 2,473.3 |
| 1000 streams | 1,000 | 405.2 | 2,452.2 |
| 2000 streams | 2,000 | 813.1 | 2,462.6 |
| 3000 streams | 3,000 | 1,219.0 | 2,469.5 |
| 4000 streams | 4,000 | 1,623.1 | 2,476.0 |
| 5000 streams | 5,000 | 2,023.6 | 2,480.9 |
| 6500 streams | 6,500 | 2,412.3 | 2,794.0 |

Highest level meeting the SLO per repetition: 6,500, 5,000; median **5,750 VUs**.

