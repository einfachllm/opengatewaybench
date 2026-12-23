# 13-chat-stream-concurrency.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,234.5 | 1,234.5 | 0.00% | 2,453.6 | 2,758.1 | 2,800.8 | 343.6 | – | – | 199.6% | 199.6% | 6.18 | 648.6 MiB | 0 | n/a (ramp) |
| r2 | 1,250.4 | 1,250.4 | 0.00% | 2,453.6 | 2,579.2 | 2,702.1 | 353.2 | – | – | 206.2% | 206.2% | 6.07 | 650.7 MiB | 0 | n/a (ramp) |
| **median** | **1,242.4** | **1,242.4** | **0.00%** | **2,453.6** | **2,668.6** | **2,751.4** | **348.4** | **–** | **–** | **202.9%** | **202.9%** | **6.12** | **649.7 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 302.4 ms / p99 348.4 ms**, **TPOT p50 21.51 ms / p99 24.38 ms**, clumped responses **0**
- Footprint: cold start **876 ms**, idle gateway memory **13.3 MiB**, stack image **39 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 214.8 | 2,455.3 |
| 1000 streams | 1,000 | 405.3 | 2,450.4 |
| 2000 streams | 2,000 | 825.8 | 2,461.0 |
| 3000 streams | 3,000 | 1,220.1 | 2,468.1 |
| 4000 streams | 4,000 | 1,625.4 | 2,471.2 |
| 5000 streams | 5,000 | 2,046.5 | 2,478.6 |
| 6500 streams | 6,500 | 2,494.3 | 2,775.1 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

