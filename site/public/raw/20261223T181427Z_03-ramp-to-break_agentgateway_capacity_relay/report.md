# 03-ramp-to-break.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 8,642.4 | 8,642.4 | 0.00% | 0.33 | 0.87 | 1.47 | 1.34 | – | – | 94.5% | 94.5% | 91.47 | 145.6 MiB | 0 | n/a (ramp) |
| r2 | 8,642.1 | 8,642.1 | 0.00% | 0.29 | 0.84 | 1.73 | 1.57 | – | – | 91.2% | 91.2% | 94.75 | 139.1 MiB | 0 | n/a (ramp) |
| **median** | **8,642.2** | **8,642.2** | **0.00%** | **0.31** | **0.86** | **1.60** | **1.46** | **–** | **–** | **92.8%** | **92.8%** | **93.11** | **142.3 MiB** | 0.00 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.00 ms**, **Δp99 0.79 ms**
- Footprint: cold start **890 ms**, idle gateway memory **13.7 MiB**, stack image **39 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500.0 | 1.75 |
| 1000 rps | 1,000 | 1,000 | 1.64 |
| 2000 rps | 2,000 | 2,000.1 | 1.44 |
| 3500 rps | 3,500 | 3,500 | 1.09 |
| 5000 rps | 5,000 | 5,000 | 0.93 |
| 7500 rps | 7,500 | 7,500.0 | 0.88 |
| 10000 rps | 10,000 | 10,000 | 0.92 |
| 15000 rps | 15,000 | 15,000 | 1.18 |
| 20000 rps | 20,000 | 19,980.3 | 1.66 |
| 25000 rps | 25,000 | 25,036.7 | 2.73 |

Highest level meeting the SLO per repetition: 25,000, 25,000; median **25,000 req/s**.

