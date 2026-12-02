# 01-chat-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.111.0 (litellm/litellm@sha256:ce00096d0127…). Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 60.3 | 47.3 | 21.63% | 5,295.5 | 120,000.2 | 120,000.8 | 120,000.8 | – | – | 100.1% | 1,117.2 MiB | 18,841 | miss |
| r2 | 60.5 | 47.5 | 21.42% | 5,549.0 | 120,000.2 | 120,000.8 | 120,000.8 | – | – | 100.1% | 1,119.2 MiB | 18,801 | miss |
| r3 | 61.3 | 47.7 | 22.21% | 4,704.9 | 120,000.2 | 120,000.9 | 120,000.8 | – | – | 100.5% | 1,114.1 MiB | 18,700 | miss |
| **median** | **60.5** | **47.5** | **21.63%** | **5,295.5** | **120,000.2** | **120,000.8** | **120,000.8** | **–** | **–** | **100.1%** | **1,117.2 MiB** | 18,801 | |

