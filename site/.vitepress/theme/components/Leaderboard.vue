<script setup lang="ts">
// Every gateway's medians side by side, sortable by any column. The best value
// in each column is highlighted; a saturated gateway and a source build are
// flagged in the row, because neither compares at face value.
import { computed, ref } from 'vue'
import {
  type Run,
  type MetricDef,
  fmtMetric,
  targetColor,
  targetName,
  bestBy,
  offeredRate,
  offeredLoadLabel,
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

// A column where every gateway ties (e.g. 0 errors) has no winner to show.
const best = computed(() => {
  const out: Record<string, number | null> = {}
  for (const m of props.metrics) {
    const vals = props.runs.map((r) => value(r, m)).filter((v): v is number => v !== null)
    out[m.key] = new Set(vals).size > 1 ? bestBy(props.runs, m) : null
  }
  return out
})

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
                <span class="ogb-th-label">{{ m.label }}<span v-if="m.key === active?.key" aria-hidden="true"> ↓</span></span>
                <span class="ogb-th-hint">{{ m.hint || m.unit }}</span>
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="run in sorted" :key="run.run" :class="{ 'is-sat': isSaturated(run, rate) }">
            <td class="ogb-td-target">
              <span class="ogb-dot" :style="{ background: targetColor(run.target) }" />
              <span class="ogb-target-name">{{ targetName(run.target) }}</span>
              <span
                v-if="run.tier === 'governance'"
                class="ogb-pill"
                title="Stateful governance tier: virtual-key auth + per-request usage/spend persistence"
              >governance</span>
              <span
                v-else-if="run.tier === 'relay'"
                class="ogb-pill is-muted"
                title="Stateless relay tier: no per-request database writes"
              >relay</span>
              <span
                v-if="run.ingress_mode === 'translated'"
                class="ogb-pill"
                title="Translates Anthropic Messages to the OpenAI chat completions upstream"
              >translated</span>
              <span
                v-else-if="run.ingress_mode === 'passthrough'"
                class="ogb-pill is-muted"
                title="Relays the Anthropic Messages body unchanged to the upstream"
              >passthrough</span>
              <span v-if="isSaturated(run, rate)" class="ogb-pill is-bad" title="Could not hold the offered rate">saturated</span>
              <span v-if="builtFromSource(run)" class="ogb-pill is-warn" title="Measured from a source build, not a pinned image">source</span>
            </td>
            <td
              v-for="m in metrics"
              :key="m.key"
              class="ogb-mono"
              :class="{ 'is-active': m.key === active?.key, 'is-best': !builtFromSource(run) && value(run, m) !== null && value(run, m) === best[m.key] }"
            >
              {{ fmtMetric(value(run, m), m.unit) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="ogb-hint ogb-lb-foot">
      <span class="ogb-best-key">Green</span> = best in column. Median of {{ runs[0]?.repetitions ?? 3 }} runs at
      {{ offeredLoadLabel(runs) }}. Click a column header to sort.
    </p>
  </div>
</template>

<style scoped>
.ogb-lb {
  margin: 20px 0 8px;
}
.ogb-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 13px;
  min-width: 700px;
}
.ogb-table th {
  background: var(--ogb-panel-2);
  color: var(--ogb-text-dim);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0;
  text-transform: none;
  text-align: right;
  padding: 0;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border);
}
.ogb-th-target {
  text-align: left !important;
  padding: 10px 12px !important;
}
.ogb-sort {
  all: unset;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  width: 100%;
  padding: 9px 12px;
  cursor: pointer;
}
.ogb-th-hint {
  font-size: 10.5px;
  font-weight: 400;
  color: var(--ogb-text-faint);
  margin-top: 1px;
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
.ogb-table th.is-active .ogb-th-label {
  color: var(--ogb-accent);
}
.ogb-table td {
  padding: 11px 12px;
  text-align: right;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border-soft);
  color: var(--ogb-text);
}
.ogb-table tr:last-child td {
  border-bottom: 0;
}
.ogb-table tbody tr:hover td {
  background-color: rgba(77, 156, 255, 0.05);
}
.ogb-table tbody tr.is-sat td {
  background-color: rgba(255, 107, 107, 0.06);
}
.ogb-table td.is-active {
  background-color: rgba(77, 156, 255, 0.05);
}
.ogb-table td.is-best {
  color: var(--ogb-good);
  font-weight: 700;
}
/* The gateway column stays visible while the numbers scroll on a phone. */
.ogb-th-target,
.ogb-td-target {
  position: sticky;
  left: 0;
  z-index: 1;
}
.ogb-td-target {
  text-align: left !important;
  background: var(--ogb-bg);
}
.ogb-table tbody tr.is-sat .ogb-td-target {
  background: #1a1316;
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
  padding: 1px 7px;
  font-size: 10.5px;
  vertical-align: middle;
}
.ogb-lb-foot {
  margin: 10px 0 0 !important;
}
.ogb-best-key {
  color: var(--ogb-good);
  font-weight: 700;
}
</style>
