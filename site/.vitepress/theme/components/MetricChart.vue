<script setup lang="ts">
// One bar chart with a metric switch, instead of a wall of small charts.
// Bars are on a true linear scale from zero. A saturated gateway would squash
// every other bar to nothing, so it is drawn off-scale (full width, hatched)
// with its real value printed, and the scale is set by the others.
import { computed, ref, watch } from 'vue'
import { type Run, type MetricDef, fmtMetric, targetColor, targetName, offeredRate, isSaturated, metricValue } from '../lib'

const props = defineProps<{ runs: Run[]; metrics: MetricDef[] }>()

const defaultKey = (ms: MetricDef[]) =>
  ms.find((m) => m.key === 'best_step_target')?.key ||
  ms.find((m) => m.key === 'p99_ms')?.key ||
  ms[0]?.key

const key = ref(defaultKey(props.metrics))

watch(
  () => props.metrics.some((m) => m.key === 'best_step_target'),
  () => {
    key.value = defaultKey(props.metrics)
  },
)

const metric = computed(() => props.metrics.find((m) => m.key === key.value) || props.metrics[0])
const rate = computed(() => offeredRate(props.runs))

const rows = computed(() => {
  const m = metric.value
  if (!m) return []
  const items = props.runs
    .map((r) => ({ run: r, value: metricValue(r, m.key) }))
    .sort((a, b) => {
      if (a.value === null && b.value === null) return 0
      if (a.value === null) return 1
      if (b.value === null) return -1
      const diff = m.better === 'higher' ? b.value - a.value : a.value - b.value
      if (diff !== 0) return diff
      return (metricValue(a.run, 'p99_ms') ?? Infinity) - (metricValue(b.run, 'p99_ms') ?? Infinity)
    })
  const onScale = items.filter((i) => i.value !== null && !isSaturated(i.run, rate.value)).map((i) => i.value as number)
  const max = Math.max(...onScale, 0)
  return items.map((i) => {
    const off = i.value !== null && (isSaturated(i.run, rate.value) || i.value > max)
    const pct = i.value === null || max === 0 ? 0 : off ? 100 : (i.value / max) * 100
    return { ...i, off, pct: i.value === null ? 0 : Math.max(pct, 1.5) }
  })
})
</script>

<template>
  <div class="ogb-chart">
    <div class="ogb-seg" role="tablist" aria-label="Metric">
      <button
        v-for="m in metrics"
        :key="m.key"
        type="button"
        role="tab"
        :aria-selected="m.key === key"
        :class="{ 'is-active': m.key === key }"
        @click="key = m.key"
      >{{ m.label }}</button>
    </div>
    <p class="ogb-hint ogb-chart-hint" v-if="metric">
      {{ metric.hint }} · {{ metric.better === 'higher' ? 'higher' : 'lower' }} is better
    </p>
    <div class="ogb-rows">
      <div v-for="r in rows" :key="r.run.run" class="ogb-row">
        <span class="ogb-row-name">
          <span class="ogb-dot" :style="{ background: targetColor(r.run.target) }" />
          <span class="ogb-row-label">{{ targetName(r.run.target) }}</span>
          <span
            v-if="r.run.tier"
            class="ogb-tag"
            :class="r.run.tier === 'governance' ? 'is-gov' : 'is-relay'"
            :title="r.run.tier === 'governance'
              ? 'G — governance tier: virtual-key auth + per-request usage/spend persistence'
              : 'R — relay tier: no per-request database writes'"
          >{{ r.run.tier === 'governance' ? 'G' : 'R' }}</span>
        </span>
        <span class="ogb-track">
          <span
            class="ogb-fill"
            :class="{ 'is-off': r.off }"
            :style="{ width: `${r.pct}%`, '--c': targetColor(r.run.target) }"
          />
        </span>
        <span class="ogb-row-val ogb-mono">
          {{ fmtMetric(r.value, metric!.unit) }}<span v-if="metric!.unit === 'req/s'"> req/s</span>
          <span v-if="r.off" class="ogb-off">off scale</span>
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ogb-chart {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
  padding: 16px;
  margin: 20px 0;
}
.ogb-seg {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.ogb-seg button {
  font: 600 12.5px/1 inherit;
  font-family: inherit;
  padding: 7px 12px;
  border-radius: 999px;
  border: 1px solid var(--ogb-border);
  background: transparent;
  color: var(--ogb-text-dim);
  cursor: pointer;
}
.ogb-seg button:hover {
  color: var(--ogb-text);
  border-color: var(--ogb-accent);
}
.ogb-seg button.is-active {
  background: var(--ogb-accent);
  border-color: var(--ogb-accent);
  color: #06111f;
}
.ogb-seg button:focus-visible {
  outline: 2px solid var(--ogb-accent);
  outline-offset: 2px;
}
.ogb-chart-hint {
  margin: 10px 0 14px !important;
}
.ogb-rows {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ogb-row {
  display: grid;
  grid-template-columns: 185px 1fr auto;
  align-items: center;
  gap: 12px;
}
.ogb-row-name {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 13px;
  font-weight: 600;
  min-width: 0;
}
.ogb-row-label {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ogb-track {
  height: 10px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 5px;
  overflow: hidden;
}
.ogb-fill {
  display: block;
  height: 100%;
  border-radius: 5px;
  background: var(--c);
  transition: width 0.4s ease;
}
.ogb-fill.is-off {
  background: repeating-linear-gradient(135deg, var(--c) 0 6px, transparent 6px 10px);
}
.ogb-row-val {
  font-size: 13px;
  font-weight: 600;
  text-align: right;
  white-space: nowrap;
  min-width: 86px;
}
.ogb-off {
  display: block;
  font-size: 10.5px;
  font-weight: 500;
  color: var(--ogb-bad);
}
@media (max-width: 520px) {
  .ogb-row {
    grid-template-columns: 78px 1fr auto;
    gap: 8px;
  }
  .ogb-row-val {
    min-width: 0;
  }
}
@media (prefers-reduced-motion: reduce) {
  .ogb-fill {
    transition: none;
  }
}
</style>
