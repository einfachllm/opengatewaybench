<script setup lang="ts">
// Small multiples: one card per metric, one bar per target. A reader compares
// shapes faster than columns; the exact number stays on the bar.
import { computed } from 'vue'
import { type Run, type MetricDef, fmtMetric, targetColor, scoreFor } from '../lib'

const props = defineProps<{ runs: Run[]; metrics: MetricDef[] }>()

const cards = computed(() =>
  props.metrics.map((m) => {
    const values = props.runs.map((r) => (r.median?.[m.key] as number | null) ?? null)
    const rows = props.runs
      .map((r) => ({
        target: r.target,
        value: (r.median?.[m.key] as number | null) ?? null,
        score: scoreFor((r.median?.[m.key] as number | null) ?? null, values, m.better),
      }))
      .sort((a, b) => b.score - a.score)
    return { metric: m, rows }
  }),
)
</script>

<template>
  <div class="ogb-metrics">
    <div v-for="c in cards" :key="c.metric.key" class="ogb-metric-card">
      <div class="ogb-metric-head">
        <span class="ogb-metric-label">{{ c.metric.label }}</span>
        <span class="ogb-metric-unit">{{ c.metric.unit }}</span>
      </div>
      <div class="ogb-metric-rows">
        <div v-for="row in c.rows" :key="row.target" class="ogb-metric-row">
          <span class="ogb-dot" :style="{ background: targetColor(row.target) }" />
          <span class="ogb-metric-target">{{ row.target }}</span>
          <span class="ogb-metric-track">
            <span
              class="ogb-metric-fill"
              :style="{
                width: row.value === null ? '0%' : `${Math.max(2, row.score * 100)}%`,
                background: targetColor(row.target),
                opacity: row.value === null ? 0 : 0.9,
              }"
            />
          </span>
          <span class="ogb-metric-val ogb-mono">{{ fmtMetric(row.value, c.metric.unit) }}</span>
        </div>
      </div>
      <div class="ogb-metric-better">
        {{ c.metric.better === 'higher' ? 'higher is better' : 'lower is better' }}
      </div>
    </div>
  </div>
</template>

<style scoped>
.ogb-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr));
  gap: 14px;
  margin: 24px 0;
}
.ogb-metric-card {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
  padding: 16px 18px;
}
.ogb-metric-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 12px;
}
.ogb-metric-label {
  font-size: 13px;
  font-weight: 650;
  color: var(--ogb-text);
}
.ogb-metric-unit {
  font-size: 10.5px;
  color: var(--ogb-text-faint);
  font-family: var(--ogb-mono);
}
.ogb-metric-rows {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.ogb-metric-row {
  display: grid;
  grid-template-columns: 8px 78px 1fr 72px;
  align-items: center;
  gap: 8px;
}
.ogb-metric-target {
  font-size: 12px;
  color: var(--ogb-text-dim);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.ogb-metric-track {
  height: 5px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 3px;
  overflow: hidden;
}
.ogb-metric-fill {
  display: block;
  height: 100%;
  border-radius: 3px;
  transition: width 0.5s cubic-bezier(0.2, 0.8, 0.2, 1);
}
.ogb-metric-val {
  font-size: 12px;
  text-align: right;
  font-weight: 600;
  color: var(--ogb-text);
}
.ogb-metric-better {
  margin-top: 11px;
  padding-top: 9px;
  border-top: 1px solid var(--ogb-border-soft);
  font-size: 10.5px;
  color: var(--ogb-text-faint);
  letter-spacing: 0.02em;
}
</style>
