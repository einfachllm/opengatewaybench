# 01-chat-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…). Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 47.0 | 34.6 | 26.30% | 5,972.3 | 120,000.2 | 120,000.7 | 120,000.7 | 1,834.87 | 30,371.43 | 100.6% | 1,165.3 MiB | 20,809 | miss |
| r2 | 48 | 35.6 | 25.76% | 5,792.2 | 120,000.3 | 120,000.8 | 120,000.8 | 1,695.25 | 42,603.39 | 100.5% | 1,179.6 MiB | 20,728 | miss |
| r3 | 48.0 | 35.4 | 26.21% | 5,941.0 | 120,000.3 | 120,000.8 | 120,000.7 | 1,961.82 | 23,626.22 | 100.5% | 1,158.1 MiB | 20,738 | miss |
| **median** | **48.0** | **35.4** | **26.21%** | **5,941.0** | **120,000.3** | **120,000.8** | **120,000.7** | **1,834.87** | **30,371.43** | **100.5%** | **1,165.3 MiB** | 20,738 | |

