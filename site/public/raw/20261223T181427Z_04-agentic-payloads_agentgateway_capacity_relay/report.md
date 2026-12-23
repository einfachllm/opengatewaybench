# 04-agentic-payloads.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 4,044.2 | 4,044.2 | 0.00% | 0.82 | 1.27 | 1.64 | 1.49 | – | – | 140.4% | 140.4% | 28.80 | 301 MiB | 0 | n/a (ramp) |
| r2 | 4,044.2 | 4,044.2 | 0.00% | 0.83 | 1.30 | 1.67 | 1.53 | – | – | 142.3% | 142.3% | 28.42 | 313.9 MiB | 0 | n/a (ramp) |
| **median** | **4,044.2** | **4,044.2** | **0.00%** | **0.82** | **1.29** | **1.65** | **1.51** | **–** | **–** | **141.3%** | **141.3%** | **28.61** | **307.4 MiB** | 0.00 | |

- Footprint: cold start **879 ms**, idle gateway memory **14.6 MiB**, stack image **39 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500.0 | 2.09 |
| 1000 rps | 1,000 | 1,000.0 | 1.82 |
| 2000 rps | 2,000 | 2,000.0 | 1.54 |
| 3500 rps | 3,500 | 3,500.0 | 1.35 |
| 5000 rps | 5,000 | 5,000 | 1.57 |
| 7500 rps | 7,500 | 7,500 | 1.53 |
| 10000 rps | 10,000 | 10,000.3 | 1.95 |

Highest level meeting the SLO per repetition: 10,000, 10,000; median **10,000 req/s**.

