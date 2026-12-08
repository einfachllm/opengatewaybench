# 03-ramp-to-break.js – bifrost – profile capacity – 1 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3,853.7 | 3,853.7 | 0.00% | 0.51 | 31.1 | 55.0 | 55.0 | – | – | 187.5% | 239.4% | 16.10 | 1,591.3 MiB | 0 | pass |
| **median** | **3,853.7** | **3,853.7** | **0.00%** | **0.51** | **31.1** | **55.0** | **55.0** | **–** | **–** | **187.5%** | **239.4%** | **16.10** | **1,591.3 MiB** | 0 | |

- Footprint: cold start **14,111 ms**, idle gateway memory **172.9 MiB**, stack image **257 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.53 |
| 1500 rps | 1,500 | 1,500 | 1.18 |
| 2500 rps | 2,500 | 2,500 | 1.78 |
| 3500 rps | 3,500 | 3,499.9 | 2.52 |
| 4500 rps | 4,500 | 4,500 | 6.28 |
| 5500 rps | 5,500 | 5,500.1 | 16.1 |
| 6500 rps | 6,500 | 6,500 | 25.4 |
| 7500 rps | 7,500 | 7,501.6 | 73.3 |

Highest level meeting the SLO per repetition: 5,500; median **5,500 req/s**.

