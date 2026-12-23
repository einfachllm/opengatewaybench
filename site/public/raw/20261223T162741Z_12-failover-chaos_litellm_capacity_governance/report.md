# 12-failover-chaos.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 307.5 | 283.2 | 7.91% | 3,437.1 | 42,634.0 | 47,743.9 | 47,743.7 | 1,415.40 | 2,626.83 | 399.0% | 404.2% | 0.76 | 5,119.0 MiB | 12,662 | miss |
| r2 | 304 | 280.2 | 7.82% | 3,374.8 | 47,021.0 | 50,269.1 | 50,269.0 | 1,388.67 | 2,765.98 | 390.2% | 395.0% | 0.77 | 5,118.0 MiB | 12,888 | miss |
| **median** | **305.8** | **281.7** | **7.86%** | **3,406.0** | **44,827.5** | **49,006.5** | **49,006.4** | **1,402.04** | **2,696.41** | **394.6%** | **399.6%** | **0.77** | **5,118.5 MiB** | 12,775 | |

- Footprint: cold start **14,814 ms**, idle gateway memory **4,348.9 MiB**, stack image **683 MiB**
- Usage accounting token loss vs fake-llm ground truth: **63.84%**
- Failover upstream amplification: **1.14x**

