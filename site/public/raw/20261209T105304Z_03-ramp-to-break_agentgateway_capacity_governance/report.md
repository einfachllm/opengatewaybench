# 03-ramp-to-break.js – agentgateway – profile capacity – 1 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3,853.8 | 3,853.8 | 0.00% | 0.24 | 0.49 | 0.67 | 0.63 | – | – | 59.0% | 103.8% | 37.12 | 133.7 MiB | 0 | pass |
| **median** | **3,853.8** | **3,853.8** | **0.00%** | **0.24** | **0.49** | **0.67** | **0.63** | **–** | **–** | **59.0%** | **103.8%** | **37.12** | **133.7 MiB** | 0 | |

- Footprint: cold start **927 ms**, idle gateway memory **15.7 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 0.85 |
| 1500 rps | 1,500 | 1,500 | 0.76 |
| 2500 rps | 2,500 | 2,500 | 0.71 |
| 3500 rps | 3,500 | 3,499.9 | 0.68 |
| 4500 rps | 4,500 | 4,499.9 | 0.63 |
| 5500 rps | 5,500 | 5,500 | 0.67 |
| 6500 rps | 6,500 | 6,500 | 0.64 |
| 7500 rps | 7,500 | 7,500.2 | 0.64 |

Highest level meeting the SLO per repetition: 7,500; median **7,500 req/s**.

