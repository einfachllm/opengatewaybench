# 03-ramp-to-break.js – agentgateway – profile capacity – 1 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3,853.8 | 3,853.8 | 0.00% | 0.25 | 0.53 | 0.75 | 0.70 | – | – | 50.0% | 50.0% | 77.03 | 135.9 MiB | 0 | pass |
| **median** | **3,853.8** | **3,853.8** | **0.00%** | **0.25** | **0.53** | **0.75** | **0.70** | **–** | **–** | **50.0%** | **50.0%** | **77.03** | **135.9 MiB** | 0 | |

- Footprint: cold start **859 ms**, idle gateway memory **15.9 MiB**, stack image **39 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 0.93 |
| 1500 rps | 1,500 | 1,500 | 0.82 |
| 2500 rps | 2,500 | 2,500 | 0.78 |
| 3500 rps | 3,500 | 3,500 | 0.76 |
| 4500 rps | 4,500 | 4,500.1 | 0.72 |
| 5500 rps | 5,500 | 5,499.9 | 0.73 |
| 6500 rps | 6,500 | 6,499.9 | 0.63 |
| 7500 rps | 7,500 | 7,500.3 | 0.68 |

Highest level meeting the SLO per repetition: 7,500; median **7,500 req/s**.

