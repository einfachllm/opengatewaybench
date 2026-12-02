---
title: Results
aside: false
---

<script setup>
import { ref, computed } from 'vue'
import { cells, metrics, datasetFor } from './.vitepress/theme/data'
import { offeredRate, isSaturated, builtFromSource } from './.vitepress/theme/lib'

const selected = ref(0)
const cell = computed(() => cells[selected.value] || null)
const data = computed(() => (cell.value ? datasetFor(cell.value.scenario, cell.value.profile) : null))
const tableMetrics = computed(() => metrics.filter((m) => m.key !== 'dropped_iterations'))

const notes = computed(() => {
  const runs = data.value?.runs || []
  const rate = offeredRate(runs)
  const out = []
  const sat = runs.filter((r) => isSaturated(r, rate))
  if (sat.length)
    out.push({ severity: 'bad', title: 'Saturated', body: `${sat.map((r) => `<code>${r.target}</code>`).join(', ')} could not hold ${rate} req/s. That is the result, not a broken run.` })
  const src = runs.filter(builtFromSource)
  if (src.length)
    out.push({ severity: 'warn', title: 'Source build', body: `${src.map((r) => `<code>${r.target}</code>`).join(', ')} was measured from a source build, not a pinned image. Reference only.` })
  const mem = new Set(runs.map((r) => r.limits?.gateway_mem_mib))
  if (mem.size > 1)
    out.push({ severity: 'info', title: 'Memory limits differ', body: 'Some gateways need more than the profile’s memory to start. Each card lists the applied limit.' })
  out.push({ severity: 'info', title: 'Fake upstream', body: 'The upstream answers in ~0 ms on one host: this is gateway overhead, not production latency.' })
  return out
})
</script>

# Results

Median of three runs per gateway. Every number links to its raw files.

<div v-if="cells.length > 1" class="ogb-switch" role="tablist">
  <button
    v-for="(c, i) in cells"
    :key="c.path"
    type="button"
    role="tab"
    :aria-selected="i === selected"
    class="ogb-switch-btn"
    :class="{ 'is-active': i === selected }"
    @click="selected = i"
  >{{ c.scenario.replace('.js', '') }} · {{ c.profile }}</button>
</div>

<template v-if="data">

<StatStrip :runs="data.runs" />

## Table

<Leaderboard :runs="data.runs" :metrics="tableMetrics" />

<CaveatList :caveats="notes" />

## Charts

<MetricGrid :runs="data.runs" :metrics="tableMetrics" />

## Per gateway

<TargetCards :runs="data.runs" :metrics="tableMetrics" />

</template>

<p v-else class="ogb-hint">No dataset in this build. Run a scenario, then <code>./run.sh publish</code>.</p>

<style scoped>
.ogb-switch {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin: 16px 0 0;
}
.ogb-switch-btn {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  color: var(--ogb-text-dim);
  font: 600 12.5px/1 var(--ogb-mono);
  padding: 8px 14px;
  border-radius: 999px;
  cursor: pointer;
}
.ogb-switch-btn:hover,
.ogb-switch-btn.is-active {
  border-color: var(--ogb-accent);
  color: var(--ogb-text);
}
.ogb-switch-btn.is-active {
  background: var(--vp-c-brand-soft);
}
</style>
