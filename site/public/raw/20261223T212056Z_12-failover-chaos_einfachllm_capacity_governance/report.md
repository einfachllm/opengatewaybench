# 12-failover-chaos.js – einfachllm – profile capacity – 2 repetition(s)

Target: einfachllm v0.5.1 (ghcr.io/einfachllm/einfachllm@sha256:0fbc9c91…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500 | 500 | 0.00% | 0.65 | 1.34 | 1.72 | 1.69 | 0 | 0.10 | 15.0% | 20.8% | 24.01 | 92.7 MiB | 0 | pass |
| r2 | 500.0 | 500.0 | 0.00% | 0.65 | 1.35 | 1.72 | 1.68 | 0 | 0.10 | 16.2% | 21.5% | 23.21 | 96.9 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.00%** | **0.65** | **1.35** | **1.72** | **1.69** | **0.00** | **0.10** | **15.6%** | **21.2%** | **23.61** | **94.8 MiB** | 0.00 | |

- Footprint: cold start **909 ms**, idle gateway memory **33.5 MiB**, stack image **233 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**
- Failover upstream amplification: **1.03x**

