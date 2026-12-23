---
title: Results
aside: false
outline: false
---

<script setup>
import { TESTS } from './.vitepress/theme/data'
const limits = { '13-chat-stream-concurrency.js': 3000, '03-ramp-to-break.js': 25, '04-agentic-payloads.js': 50 }
const ramps = TESTS.filter((t) => limits[t.id])
</script>

# Results

The highest load each gateway handled within the limit. Same machine, same load, same rules for all. Measured on 23 December 2026, two repetitions.

## Governance

The gateway writes a usage record to the database for every request.

<ResultsTable tier="governance" />

## Relay

The gateway writes nothing per request.

<ResultsTable tier="relay" />

- **≥** means the gateway passed the highest level we tested. **<** means it failed the lowest one.
- Two values, such as 2,000–3,000, mean the two repetitions differ.
- **N/A**: Kong's open-source version has no failover between models.
- CPU and RAM are measured while the gateway handles 1,000 req/s. 100% CPU is one full core. Every gateway has 4 cores and 5 GB of RAM.
- LiteLLM is overloaded at 500 req/s and above, so its CPU, RAM and failover numbers show an overloaded gateway.

## The tests

<ul>
  <li v-for="t in TESTS" :key="t.id"><strong>{{ t.name }}</strong> ({{ t.limit }}): {{ t.text }}</li>
</ul>

## Response time at each level

Mean p99 of the two repetitions. Red is over the limit. A ramp stops early once a gateway has clearly failed. A level can also fail because of errors, which this table does not show.

<template v-for="t in ramps" :key="t.id">
  <h3>{{ t.name }} <small>({{ t.unit }}, {{ t.limit }})</small></h3>
  <p>Governance</p>
  <LatencyTable :scenario="t.id" tier="governance" :limit="limits[t.id]" />
  <p>Relay</p>
  <LatencyTable :scenario="t.id" tier="relay" :limit="limits[t.id]" />
</template>

## Good to know

- The AI model is simulated, so these numbers show the gateway only, not a real provider.
- This benchmark is maintained by the makers of einfachllm. After the first results, einfachllm shipped a fix for large agentic requests, and all its tests were repeated on the new release. Before the fix it reached 3,500 agentic req/s.
- Kong was repeated after we found that our setup limited it to one worker process.
- Bifrost ran out of memory (5 GB) and crashed at 3,500 agentic req/s in every run.
- Some LiteLLM worker processes were killed because they ran out of memory.
