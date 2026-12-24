# 17-messages-stream-concurrency.js – baseline – profile capacity – 2 repetition(s)

Target: fake-llm direct baseline (no gateway). Gateway overhead from direct fake-llm baseline (no gateway).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,240.4 | 1,240.4 | 0.00% | 2,461.7 | 2,695.6 | 3,103.8 | 320.1 | – | – | –% | –% | – | – MiB | 0 | n/a (ramp) |
| r2 | 1,248.1 | 1,248.1 | 0.00% | 2,458.4 | 2,620.9 | 2,739.2 | 306.1 | – | – | –% | –% | – | – MiB | 0 | n/a (ramp) |
| **median** | **1,244.3** | **1,244.3** | **0.00%** | **2,460.0** | **2,658.3** | **2,921.5** | **313.1** | **–** | **–** | **–%** | **–%** | **–** | **– MiB** | 0.00 | |

- SSE streaming: **TTFT p50 301.4 ms / p99 313.1 ms**, **TPOT p50 21.16 ms / p99 25.67 ms**, clumped responses **0**
- Footprint: cold start **2,798 ms**, idle gateway memory **– MiB**, stack image **– MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200 | 2,457.7 |
| 1000 streams | 1,000 | 405.4 | 2,455.6 |
| 2000 streams | 2,000 | 817.4 | 2,462.4 |
| 3000 streams | 3,000 | 1,219.7 | 2,470.5 |
| 4000 streams | 4,000 | 1,623.5 | 2,475.5 |
| 5000 streams | 5,000 | 1,993.9 | 2,594.9 |
| 6500 streams | 6,500 | 2,541.7 | 2,963.5 |

Highest level meeting the SLO per repetition: 5,000, 6,500; median **5,750 VUs**.

