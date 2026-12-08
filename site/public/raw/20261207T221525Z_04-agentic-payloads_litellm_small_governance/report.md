# 04-agentic-payloads.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 46 | 46 | 0.00% | 5,578.2 | 20,592.6 | 38,216.4 | 38,216.1 | 2,378.73 | 35,799.25 | 100.5% | 102.5% | 0.45 | 1,668.1 MiB | 563 | miss |
| r2 | 46.1 | 46.1 | 0.00% | 5,409.0 | 22,938.9 | 38,697.3 | 38,697.1 | 2,237.26 | 36,133.44 | 100.5% | 103.3% | 0.45 | 1,648.6 MiB | 555 | miss |
| r3 | 46.2 | 46.2 | 0.00% | 5,700.3 | 16,863.9 | 29,339.6 | 29,339.4 | 2,330.42 | 12,108.61 | 100.5% | 102.7% | 0.45 | 1,679.4 MiB | 541 | miss |
| **median** | **46.1** | **46.1** | **0.00%** | **5,578.2** | **20,592.6** | **38,216.4** | **38,216.1** | **2,330.42** | **35,799.25** | **100.5%** | **102.7%** | **0.45** | **1,668.1 MiB** | 555 | |

- Footprint: cold start **26,952 ms**, idle gateway memory **1,321.0 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **33.08%**

