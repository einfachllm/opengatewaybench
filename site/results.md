---
title: Results
aside: false
outline: false
---

<script setup>
import { STREAM_TESTS, TESTS } from './.vitepress/theme/data'
const limits = { '13-chat-stream-concurrency.js': 3000, '17-messages-stream-concurrency.js': 3000, '03-ramp-to-break.js': 25, '04-agentic-payloads.js': 50 }
const ramps = TESTS.filter((t) => limits[t.id])
const streams = ramps.filter((t) => STREAM_TESTS.includes(t.id))
const requests = ramps.filter((t) => !STREAM_TESTS.includes(t.id))
</script>

# Results

The highest load each gateway handled within the limit. Measured on 23 and 24 December 2026, two repetitions.

## Governance

With a usage record in the database for every request.

<ResultsTable tier="governance" />

## Relay

Without writing anything per request.

<ResultsTable tier="relay" />

- **≥** passed the highest level tested. **<** failed the lowest one.
- **2,000–3,000**: the two repetitions differ.
- <strong>\*\*</strong> [lost usage records](#lost-usage-records) with default buffer settings.
- **N/A**: not supported. LiteLLM's fast Messages server needs usage records, so it has no relay result.
- **Translates**: converts between the Anthropic and OpenAI formats. **Passes through**: forwards unchanged, which is less work.
- CPU and RAM at 1,000 req/s. 100% CPU is one of four cores. LiteLLM is already overloaded at this rate.

## The tests

<ul>
  <li v-for="t in TESTS" :key="t.id"><strong>{{ t.name }}</strong> ({{ t.limit }}): {{ t.text }}</li>
</ul>

## Added latency while streaming

The p99 of a full answer, compared with the same test **without a gateway** (first row). The smaller number is the total time.

- **< 20 ms**: no measurable difference.
- **Only a total time**: the runs without a gateway were not steady enough to compare.
- **Red**: over the 3 s limit, or more than 1% errors.
- **–**: no result. The ramp stops once a gateway has clearly failed.

**6,500 streams is the limit of our test setup.** Two of four runs without a gateway also missed the 3 s limit there, so do not compare times at this level.

<template v-for="t in streams" :key="t.id">
  <h3>{{ t.name }} <small>({{ t.unit }}, {{ t.limit }})</small></h3>
  <p>Governance</p>
  <LatencyTable :scenario="t.id" tier="governance" :limit="limits[t.id]" added />
  <p>Relay</p>
  <LatencyTable :scenario="t.id" tier="relay" :limit="limits[t.id]" added />
</template>

## Response time at each level

The full p99, with nothing subtracted. Red is over the limit. Errors are not shown here.

<template v-for="t in requests" :key="t.id">
  <h3>{{ t.name }} <small>({{ t.unit }}, {{ t.limit }})</small></h3>
  <p>Governance</p>
  <LatencyTable :scenario="t.id" tier="governance" :limit="limits[t.id]" />
  <p>Relay</p>
  <LatencyTable :scenario="t.id" tier="relay" :limit="limits[t.id]" />
</template>

## Lost usage records

Answered requests without a usage record in the database. This covers the whole run, including levels a gateway failed.

<LostRecordsTable />

- **GoModel** dropped records because its buffer was full, in Streaming and Messages also at levels it passed.
- **Bifrost** dropped records in Streaming and Ramp only above the level it passed. In Agentic it crashed.
- **LiteLLM** was overloaded. In Messages it ran out of memory. For the other tests we do not know the cause.
- **einfachllm** lost 2% in one of two Agentic runs before v0.5.1. The table shows v0.5.1.

All gateways ran with their **default buffer settings**. Larger buffers may reduce the loss.

## Good to know

- We make einfachllm. After the first results we fixed how it handles large agentic requests and repeated all its tests. Before the fix it reached 3,500 agentic req/s.
- Kong was repeated because our setup had limited it to one worker process.
- With 5 GB of RAM, Bifrost ran out of memory at 3,500 agentic req/s and LiteLLM at 4,000 Messages streams, in every run.
- LiteLLM uses its new Rust server for Messages and its Python server for the other tests.
- The AI model is simulated, so the numbers show the gateway, not a real provider.
