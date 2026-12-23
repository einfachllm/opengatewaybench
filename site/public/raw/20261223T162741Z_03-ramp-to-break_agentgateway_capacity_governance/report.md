# 03-ramp-to-break.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 8,642.3 | 8,642.3 | 0.00% | 0.30 | 0.93 | 2.92 | 2.79 | – | – | 111.6% | 170.6% | 50.66 | 169.5 MiB | 0 | n/a (ramp) |
| r2 | 8,642.2 | 8,642.2 | 0.00% | 0.34 | 0.93 | 2.56 | 2.42 | – | – | 113.9% | 172.9% | 49.98 | 171.6 MiB | 0 | n/a (ramp) |
| **median** | **8,642.3** | **8,642.3** | **0.00%** | **0.32** | **0.93** | **2.74** | **2.61** | **–** | **–** | **112.8%** | **171.7%** | **50.32** | **170.6 MiB** | 0.00 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.00 ms**, **Δp99 1.78 ms**
- Footprint: cold start **939 ms**, idle gateway memory **15.5 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.32 |
| 1000 rps | 1,000 | 1,000 | 1.32 |
| 2000 rps | 2,000 | 2,000.0 | 1.23 |
| 3500 rps | 3,500 | 3,500.0 | 1.00 |
| 5000 rps | 5,000 | 5,000.0 | 0.92 |
| 7500 rps | 7,500 | 7,500.0 | 0.91 |
| 10000 rps | 10,000 | 10,000.0 | 0.94 |
| 15000 rps | 15,000 | 15,000 | 1.40 |
| 20000 rps | 20,000 | 20,000.0 | 2.88 |
| 25000 rps | 25,000 | 25,001.3 | 5.11 |

Highest level meeting the SLO per repetition: 25,000, 25,000; median **25,000 req/s**.

