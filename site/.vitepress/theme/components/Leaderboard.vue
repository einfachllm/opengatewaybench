<script setup lang="ts">
// The page's centre of gravity: every target's measured numbers side by side,
// sorted by the metric the reader cares about. A saturation cell is a real
// result (the gateway could not hold the offered rate), so it is shown rather
// than hidden - but marked, because "0.6 req/s" and "200 req/s" must never be
// read as comparable throughput.
import { computed, ref } from 'vue'
import { type Run, type MetricDef, fmtMetric, targetColor, scoreFor, bestBy } from '../lib'

const props = defineProps<{
  runs: Run[]
  metrics: MetricDef[]
  scenario?: string
  profile?: string
}>()

const sortKey = ref('achieved_rps')

const activeMetric = computed<MetricDef>(
  () => props.metrics.find((m) => m.key === sortKey.value) || props.metrics[0],
)

const sorted = computed(() => {
  const m = activeMetric.value
  return [...props.runs].sort((a, b) => {
    const av = a.median?.[m.key]
    const bv = b.median?.[m.key]
    if (av === null || av === undefined) return 1
    if (bv === null || bv === undefined) return -1
    return m.better === 'higher' ? bv - av : av - bv
  })
})

function colValue(run: Run, m: MetricDef): number | null {
  return (run.median?.[m.key] as number | null) ?? null
}

function colScore(run: Run, m: MetricDef): number {
  return scoreFor(
    colValue(run, m),
    props.runs.map((r) => colValue(r, m)),
    m.better,
  )
}

const best = computed(() => bestBy(props.runs, activeMetric.value))

// The offered rate comes from the run itself (the plan's target), not a
// constant: a page that hard-codes 200 req/s would lie the moment the
// scenario changes.
const offeredRate = computed(() => {
  const first = props.runs[0]
  if (!first) return null
  const t = first.params?.RATE
  return t ? Number(t) : null
})

// A target "saturated" when it could not deliver most of the offered rate.
function isSaturated(run: Run): boolean {
  const rate = offeredRate.value
  const got = run.median?.achieved_rps
  if (!rate || typeof got !== 'number') return false
  return got < rate * 0.9
}

const hasSLO = computed(() => props.runs.some((r) => r.slo_passed === false))
</script>

<template>
  <div class="ogb-lb">
    <div class="ogb-lb-head">
      <div>
        <p class="ogb-eyebrow">Leaderboard</p>
        <h3 class="ogb-lb-title">
          {{ scenario || 'Scenario' }}
          <span class="ogb-lb-sub" v-if="profile">· {{ profile }} profile</span>
        </h3>
        <p class="ogb-hint">
          Sorted by <strong>{{ activeMetric.label.toLowerCase() }}</strong
          >. Click a column to re-sort. {{ runs.length }} targets, same workload.
          <template v-if="offeredRate"> Offered <b>{{ offeredRate }} req/s</b>.</template>
        </p>
      </div>
      <div class="ogb-lb-legend">
        <span class="ogb-pill" v-for="r in runs" :key="r.target">
          <span class="ogb-dot" :style="{ background: targetColor(r.target) }" />{{ r.target }}
        </span>
      </div>
    </div>

    <div class="ogb-table-wrap">
      <table class="ogb-table">
        <thead>
          <tr>
            <th class="ogb-th-rank">#</th>
            <th class="ogb-th-target">Gateway</th>
            <th
              v-for="m in metrics"
              :key="m.key"
              class="ogb-th-metric"
              :class="{ 'is-active': m.key === sortKey }"
              @click="sortKey = m.key"
              :title="`Sort by ${m.label} (${m.better} is better)`"
            >
              {{ m.label }}
              <span class="ogb-unit">{{ m.unit }}</span>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(run, i) in sorted" :key="run.run" :class="{ 'is-sat': isSaturated(run) }">
            <td class="ogb-td-rank ogb-mono">{{ i + 1 }}</td>
            <td class="ogb-td-target">
              <span class="ogb-dot" :style="{ background: targetColor(run.target) }" />
              <span class="ogb-target-name">{{ run.target }}</span>
              <span v-if="isSaturated(run)" class="ogb-pill is-bad">saturated</span>
            </td>
            <td
              v-for="m in metrics"
              :key="m.key"
              class="ogb-td-metric ogb-mono"
              :class="{ 'is-active': m.key === sortKey }"
            >
              <div class="ogb-cell">
                <span class="ogb-val" :class="{ 'is-null': colValue(run, m) === null }">
                  {{ fmtMetric(colValue(run, m), m.unit) }}
                </span>
                <span
                  v-if="m.key === activeMetric.key && colValue(run, m) !== null"
                  class="ogb-bar"
                  :style="{
                    width: `${Math.max(4, colScore(run, m) * 100)}%`,
                    background: targetColor(run.target),
                  }"
                />
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="ogb-hint ogb-lb-foot">
      <template v-if="hasSLO">
        <span class="ogb-pill is-warn">SLO miss</span> marks a run that crossed its
        thresholds: the offered rate was not held. That is a result, not a broken
        run.
      </template>
      Gateway CPU and memory are the container limits applied by Docker, as recorded
      in <code>meta.json</code>. A <span class="ogb-pill is-muted">–</span> means the
      target does not expose the metric.
    </p>
  </div>
</template>

<style scoped>
.ogb-lb {
  background: linear-gradient(180deg, var(--ogb-panel) 0%, var(--ogb-bg-soft) 100%);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius);
  padding: 24px;
  margin: 28px 0;
}
.ogb-lb-head {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  align-items: flex-start;
  flex-wrap: wrap;
  margin-bottom: 18px;
}
.ogb-lb-title {
  margin: 0 0 6px;
  font-size: 20px;
  letter-spacing: -0.02em;
}
.ogb-lb-sub {
  color: var(--ogb-text-faint);
  font-weight: 500;
}
.ogb-lb-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  max-width: 420px;
}

.ogb-table-wrap {
  overflow-x: auto;
  border: 1px solid var(--ogb-border-soft);
  border-radius: var(--ogb-radius-sm);
}
.ogb-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
  min-width: 760px;
}
.ogb-table th {
  background: var(--ogb-panel-2);
  color: var(--ogb-text-dim);
  font-size: 10.5px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  font-weight: 600;
  text-align: right;
  padding: 12px 14px;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border);
}
.ogb-th-rank,
.ogb-th-target {
  text-align: left !important;
}
.ogb-th-metric {
  cursor: pointer;
  user-select: none;
  transition: color 0.15s, background 0.15s;
}
.ogb-th-metric:hover {
  color: var(--ogb-text);
  background: var(--ogb-th-hover);
}
.ogb-th-metric.is-active {
  color: var(--ogb-accent);
}
.ogb-unit {
  color: var(--ogb-text-faint);
  font-weight: 500;
  margin-left: 4px;
  font-size: 9.5px;
}

.ogb-table td {
  padding: 12px 14px;
  text-align: right;
  border-bottom: 1px solid var(--ogb-border-soft);
}
.ogb-table tr:last-child td {
  border-bottom: 0;
}
.ogb-table tbody tr {
  transition: background 0.12s;
}
.ogb-table tbody tr:hover {
  background: var(--ogb-row-hover);
}
.ogb-table tbody tr.is-sat {
  background: var(--ogb-row-bad-bg);
}
.ogb-td-rank {
  color: var(--ogb-text-faint);
  width: 44px;
  text-align: left !important;
}
.ogb-td-target {
  text-align: left !important;
  white-space: nowrap;
}
.ogb-td-target .ogb-dot {
  display: inline-block;
  margin-right: 9px;
  vertical-align: middle;
}
.ogb-target-name {
  font-weight: 600;
  vertical-align: middle;
}
.ogb-td-target .ogb-pill {
  margin-left: 9px;
}
.ogb-td-metric.is-active {
  background: var(--ogb-cell-active);
}
.ogb-cell {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}
.ogb-val {
  font-weight: 600;
  color: var(--ogb-text);
}
.ogb-val.is-null {
  color: var(--ogb-text-faint);
  font-weight: 400;
}
.ogb-bar {
  height: 2.5px;
  border-radius: 2px;
  min-width: 4px;
  opacity: 0.85;
}
.ogb-lb-foot {
  margin: 16px 0 0;
}
.ogb-lb-foot .ogb-pill {
  margin-right: 4px;
}
</style>
