# 13-chat-stream-concurrency.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,253.2 | 1,253.2 | 0.00% | 2,453.7 | 2,534.1 | 2,580.0 | 365.3 | – | – | 211.8% | 242.4% | 5.17 | 656.4 MiB | 0 | n/a (ramp) |
| r2 | 1,254.5 | 1,254.5 | 0.00% | 2,454.6 | 2,520.5 | 2,566.4 | 372.7 | – | – | 216.9% | 247.7% | 5.06 | 655.7 MiB | 0 | n/a (ramp) |
| **median** | **1,253.8** | **1,253.8** | **0.00%** | **2,454.1** | **2,527.3** | **2,573.2** | **369.0** | **–** | **–** | **214.3%** | **245.1%** | **5.12** | **656.0 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 302.6 ms / p99 369.0 ms**, **TPOT p50 21.50 ms / p99 22.48 ms**, clumped responses **0**
- Footprint: cold start **924 ms**, idle gateway memory **14.2 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 212.8 | 2,453.8 |
| 1000 streams | 1,000 | 405.0 | 2,456.2 |
| 2000 streams | 2,000 | 826.7 | 2,462.4 |
| 3000 streams | 3,000 | 1,219.7 | 2,470.0 |
| 4000 streams | 4,000 | 1,626.1 | 2,471.6 |
| 5000 streams | 5,000 | 2,039.4 | 2,474.6 |
| 6500 streams | 6,500 | 2,581.6 | 2,602.2 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

