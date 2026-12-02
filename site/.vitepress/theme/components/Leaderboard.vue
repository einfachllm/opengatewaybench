<script setup lang="ts">
// Every target's medians side by side, sortable by any metric. A saturated
// target (could not hold the offered rate) and a build from source are flagged
// in the row, because neither is comparable to the others at face value.
import { computed, ref } from 'vue'
import {
  type Run,
  type MetricDef,
  fmtMetric,
  targetColor,
  scoreFor,
  offeredRate,
  isSaturated,
  builtFromSource,
} from '../lib'

const props = defineProps<{ runs: Run[]; metrics: MetricDef[] }>()

const sortKey = ref('p99_ms')

const active = computed<MetricDef | undefined>(
  () => props.metrics.find((m) => m.key === sortKey.value) || props.metrics[0],
)

const rate = computed(() => offeredRate(props.runs))

const value = (run: Run, m: MetricDef): number | null => {
  const v = run.median?.[m.key]
  return typeof v === 'number' && !Number.isNaN(v) ? v : null
}

const sorted = computed(() => {
  const m = active.value
  if (!m) return props.runs
  return [...props.runs].sort((a, b) => {
    const av = value(a, m)
    const bv = value(b, m)
    if (av === null) return 1
    if (bv === null) return -1
    return m.better === 'higher' ? bv - av : av - bv
  })
})

function score(run: Run, m: MetricDef): number {
  return scoreFor(value(run, m), props.runs.map((r) => value(r, m)), m.better)
}
</script>

<template>
  <div class="ogb-lb">
    <div class="ogb-table-wrap">
      <table class="ogb-table">
        <thead>
          <tr>
            <th class="ogb-th-target">Gateway</th>
            <th
              v-for="m in metrics"
              :key="m.key"
              :aria-sort="m.key === active?.key ? (m.better === 'higher' ? 'descending' : 'ascending') : 'none'"
              :class="{ 'is-active': m.key === active?.key }"
            >
              <button type="button" class="ogb-sort" @click="sortKey = m.key" :title="`Sort by ${m.label} (${m.better} is better)`">
                {{ m.label }}<span v-if="m.unit" class="ogb-unit">{{ m.unit }}</span>
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="run in sorted" :key="run.run" :class="{ 'is-sat': isSaturated(run, rate) }">
            <td class="ogb-td-target">
              <span class="ogb-dot" :style="{ background: targetColor(run.target) }" />
              <span class="ogb-target-name">{{ run.target }}</span>
              <span v-if="isSaturated(run, rate)" class="ogb-pill is-bad" title="Could not hold the offered rate">saturated</span>
              <span v-if="builtFromSource(run)" class="ogb-pill is-warn" title="Measured from a source build, not a pinned image">source build</span>
            </td>
            <td v-for="m in metrics" :key="m.key" class="ogb-mono" :class="{ 'is-active': m.key === active?.key }">
              <span class="ogb-val" :class="{ 'is-null': value(run, m) === null }">
                {{ fmtMetric(value(run, m), m.unit) }}
              </span>
              <span
                v-if="m.key === active?.key && value(run, m) !== null"
                class="ogb-bar"
                :style="{ width: `${Math.max(6, score(run, m) * 100)}%`, background: targetColor(run.target) }"
              />
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="ogb-hint ogb-lb-foot">
      Median of {{ runs[0]?.repetitions ?? 3 }} runs at {{ rate }} req/s offered. Click a column to sort.
      CPU and memory are measured usage of the gateway container.
    </p>
  </div>
</template>

<style scoped>
.ogb-lb {
  margin: 20px 0 8px;
}
.ogb-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
  min-width: 720px;
}
.ogb-table th {
  background: var(--ogb-panel-2);
  color: var(--ogb-text-dim);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.02em;
  text-transform: none;
  text-align: right;
  padding: 0;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border);
}
.ogb-th-target {
  text-align: left !important;
  padding: 10px 10px !important;
}
.ogb-sort {
  all: unset;
  box-sizing: border-box;
  display: block;
  width: 100%;
  padding: 10px 10px;
  text-align: right;
  cursor: pointer;
}
.ogb-sort:hover,
.ogb-sort:focus-visible {
  color: var(--ogb-text);
  background: #202634;
}
.ogb-sort:focus-visible {
  outline: 2px solid var(--ogb-accent);
  outline-offset: -2px;
}
.ogb-table th.is-active .ogb-sort {
  color: var(--ogb-accent);
}
.ogb-unit {
  color: var(--ogb-text-faint);
  font-weight: 500;
  margin-left: 4px;
  font-size: 10px;
}
.ogb-table td {
  padding: 10px 10px;
  text-align: right;
  border-bottom: 1px solid var(--ogb-border-soft);
  vertical-align: middle;
}
.ogb-table tr:last-child td {
  border-bottom: 0;
}
.ogb-table tbody tr:hover {
  background: rgba(77, 156, 255, 0.05);
}
.ogb-table tbody tr.is-sat {
  background: rgba(255, 107, 107, 0.05);
}
.ogb-table td.is-active {
  background: rgba(77, 156, 255, 0.05);
}
.ogb-td-target {
  text-align: left !important;
  white-space: nowrap;
}
.ogb-td-target .ogb-dot {
  display: inline-block;
  margin-right: 8px;
  vertical-align: middle;
}
.ogb-target-name {
  font-weight: 600;
  vertical-align: middle;
}
.ogb-td-target .ogb-pill {
  margin-left: 6px;
  padding: 2px 7px;
  font-size: 11px;
  vertical-align: middle;
}
.ogb-val {
  display: block;
  white-space: nowrap;
  font-weight: 600;
  color: var(--ogb-text);
}
.ogb-val.is-null {
  color: var(--ogb-text-faint);
  font-weight: 400;
}
.ogb-bar {
  display: block;
  margin: 4px 0 0 auto;
  height: 3px;
  border-radius: 2px;
}
.ogb-lb-foot {
  margin: 10px 0 0;
}
</style>
