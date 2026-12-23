# 17-messages-stream-concurrency.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,259.9 | 1,259.9 | 0.00% | 2,452.2 | 2,501.1 | 2,535.3 | 351.4 | – | – | 200.0% | 200.0% | 6.30 | 660.5 MiB | 0 | n/a (ramp) |
| r2 | 1,259.3 | 1,259.3 | 0.00% | 2,450.7 | 2,501.4 | 2,537.4 | 358.0 | – | – | 200.6% | 200.6% | 6.28 | 658 MiB | 0 | n/a (ramp) |
| **median** | **1,259.6** | **1,259.6** | **0.00%** | **2,451.5** | **2,501.2** | **2,536.4** | **354.7** | **–** | **–** | **200.3%** | **200.3%** | **6.29** | **659.2 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 302.5 ms / p99 354.7 ms**, **TPOT p50 21.06 ms / p99 21.72 ms**, clumped responses **0**
- Footprint: cold start **870 ms**, idle gateway memory **13.1 MiB**, stack image **39 MiB**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200 | 2,457.2 |
| 1000 streams | 1,000 | 405.2 | 2,450.7 |
| 2000 streams | 2,000 | 817.7 | 2,461.8 |
| 3000 streams | 3,000 | 1,220.9 | 2,465.7 |
| 4000 streams | 4,000 | 1,625.5 | 2,470.4 |
| 5000 streams | 5,000 | 2,055.7 | 2,470.8 |
| 6500 streams | 6,500 | 2,622.3 | 2,558.6 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

