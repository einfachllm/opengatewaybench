# 04-agentic-payloads.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,850.5 | 1,850.5 | 0.00% | 231.5 | 1,790.4 | 4,644.2 | 4,644.1 | – | – | 280.4% | 298.5% | 6.20 | 3,050.5 MiB | 154,541 | n/a (ramp) |
| r2 | 1,952.4 | 1,952.4 | 0.00% | 240.3 | 1,594.3 | 2,397.7 | 2,397.6 | – | – | 283.0% | 300.7% | 6.49 | 3,250.2 MiB | 142,179 | n/a (ramp) |
| **median** | **1,901.4** | **1,901.4** | **0.00%** | **235.9** | **1,692.3** | **3,520.9** | **3,520.8** | **–** | **–** | **281.7%** | **299.6%** | **6.35** | **3,150.3 MiB** | 148,360 | |

- Footprint: cold start **1,269 ms**, idle gateway memory **10.9 MiB**, stack image **162 MiB**
- Usage accounting token loss vs fake-llm ground truth: **60.01%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500.0 | 3.04 |
| 1000 rps | 1,000 | 1,000.0 | 3.54 |
| 2000 rps | 2,000 | 2,000.0 | 5.84 |
| 3500 rps | 3,500 | 3,338.6 | 838.4 |
| 5000 rps | 5,000 | 3,219.8 | 2,173.6 |
| 7500 rps | 7,500 | 1,530.7 | 5,878.9 |

Highest level meeting the SLO per repetition: 2,000, 2,000; median **2,000 req/s**.

