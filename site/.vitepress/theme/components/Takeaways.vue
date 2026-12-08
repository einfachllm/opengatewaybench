<script setup lang="ts">
// The answer before the table: who is best on the metrics people ask about
// first. Derived from the data only.
import { computed } from 'vue'
import {
  type Run,
  type MetricDef,
  fmtMetric,
  targetColor,
  targetName,
  builtFromSource,
  metricValue,
  hasRampMetric,
} from '../lib'

const props = defineProps<{ runs: Run[]; metrics: MetricDef[] }>()

const BASE_TILES = [
  { key: 'p99_ms', fallbackKey: 'p99_ms', title: 'Lowest latency' },
  { key: 'stack_cpu_avg_pct', fallbackKey: 'gw_cpu_avg_pct', title: 'Lowest stack CPU' },
  { key: 'stack_mem_max_mib', fallbackKey: 'gw_mem_max_mib', title: 'Lowest stack memory' },
]

const tiles = computed(() => {
  const defs = hasRampMetric(props.runs)
    ? [{ key: 'best_step_target', fallbackKey: 'best_step_target', title: 'Max sustainable rate' }, ...BASE_TILES]
    : BASE_TILES
  return defs.flatMap((t) => {
    const m =
      props.metrics.find((x) => x.key === t.key && props.runs.some((r) => metricValue(r, x.key) !== null)) ||
      props.metrics.find((x) => x.key === t.fallbackKey)
    if (!m) return []
    let best: Run | null = null
    for (const r of props.runs) {
      if (builtFromSource(r)) continue
      const v = metricValue(r, m.key)
      if (v === null) continue
      const bv = best ? metricValue(best, m.key) : null
      const better =
        bv === null ||
        (m.better === 'lower' ? v < bv : v > bv) ||
        (v === bv && (metricValue(r, 'p99_ms') ?? Infinity) < (best ? (metricValue(best, 'p99_ms') ?? Infinity) : Infinity))
      if (better) best = r
    }
    if (!best) return []
    const val = metricValue(best, m.key)
    if (val === null) return []
    return [{ ...t, metric: m, run: best, value: val }]
  })
})
</script>

<template>
  <div class="ogb-tk">
    <div v-for="t in tiles" :key="t.key" class="ogb-tk-tile" :style="{ '--accent': targetColor(t.run.target) }">
      <div class="ogb-tk-title">{{ t.title }} <span>{{ t.metric.hint }}</span></div>
      <div class="ogb-tk-name">
        <span class="ogb-dot" :style="{ background: targetColor(t.run.target) }" />{{ targetName(t.run.target) }}<span
          v-if="t.run.tier"
          class="ogb-tag"
          :class="t.run.tier === 'governance' ? 'is-gov' : 'is-relay'"
          :title="t.run.tier === 'governance'
            ? 'G — governance tier: virtual-key auth + per-request usage/spend persistence'
            : 'R — relay tier: no per-request database writes'"
        >{{ t.run.tier === 'governance' ? 'G' : 'R' }}</span>
        <span v-if="builtFromSource(t.run)" class="ogb-pill is-warn" title="Measured from a source build, not a pinned image">source build</span>
      </div>
      <div class="ogb-tk-value ogb-mono">{{ fmtMetric(t.value, t.metric.unit) }}<template v-if="t.metric.unit === 'req/s'"> req/s</template></div>
    </div>
  </div>
</template>

<style scoped>
.ogb-tk {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 150px), 1fr));
  gap: 12px;
  margin: 20px 0;
}
.ogb-tk-tile {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-left: 3px solid var(--accent);
  border-radius: var(--ogb-radius-sm);
  padding: 14px 16px;
  min-width: 0;
}
.ogb-tk-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--ogb-text-dim);
}
.ogb-tk-title span {
  font-weight: 400;
  color: var(--ogb-text-faint);
}
.ogb-tk-title span::before {
  content: ' · ';
}
.ogb-tk-name {
  margin-top: 8px;
  font-size: 16px;
  font-weight: 700;
  line-height: 1.35;
  color: var(--ogb-text);
}
.ogb-tk-name .ogb-dot {
  display: inline-block;
  margin-right: 6px;
  vertical-align: middle;
}
.ogb-tk-name .ogb-tag {
  margin-left: 6px;
  vertical-align: middle;
}
.ogb-tk-name .ogb-pill {
  font-size: 10.5px;
  padding: 1px 7px;
  margin-left: 6px;
  vertical-align: middle;
}
.ogb-tk-value {
  margin-top: 2px;
  font-size: 14px;
  color: var(--ogb-text-dim);
}
@media (max-width: 520px) {
  .ogb-tk {
    gap: 8px;
  }
  .ogb-tk-tile {
    padding: 10px 12px;
  }
  .ogb-tk-title span {
    display: block;
  }
  .ogb-tk-title span::before {
    content: none;
  }
  .ogb-tk-name {
    font-size: 15px;
  }
}
</style>
