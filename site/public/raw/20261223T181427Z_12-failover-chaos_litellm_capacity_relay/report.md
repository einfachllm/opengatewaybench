# 12-failover-chaos.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 319.8 | 319.8 | 0.00% | 3,721.6 | 45,594.7 | 52,070.5 | 52,070.4 | 1,614.85 | 15,995.31 | 401.1% | 403.9% | 0.79 | 5,047.3 MiB | 11,915 | miss |
| r2 | 321.4 | 315.8 | 1.75% | 3,574.7 | 47,149.2 | 53,176.9 | 53,176.8 | 1,559.88 | 15,676.96 | 400.2% | 404.0% | 0.80 | 5,112.8 MiB | 11,820 | miss |
| **median** | **320.6** | **317.8** | **0.88%** | **3,648.2** | **46,371.9** | **52,623.7** | **52,623.6** | **1,587.36** | **15,836.13** | **400.6%** | **404.0%** | **0.79** | **5,080.1 MiB** | 11,867.5 | |

- Footprint: cold start **14,870 ms**, idle gateway memory **4,350.5 MiB**, stack image **683 MiB**
- Failover upstream amplification: **1.19x**

