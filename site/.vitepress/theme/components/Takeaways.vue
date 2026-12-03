<script setup lang="ts">
// The answer before the table: who is best on the metrics people ask about
// first, and who could not keep up at all. Derived from the data only.
import { computed } from 'vue'
import {
  type Run,
  type MetricDef,
  fmtMetric,
  targetColor,
  targetName,
  offeredRate,
  offeredLoadLabel,
  loadUnit,
  isSaturated,
  builtFromSource,
} from '../lib'

const props = defineProps<{ runs: Run[]; metrics: MetricDef[] }>()

const TILES = [
  { key: 'p99_ms', fallbackKey: 'p99_ms', title: 'Lowest latency' },
  { key: 'stack_cpu_avg_pct', fallbackKey: 'gw_cpu_avg_pct', title: 'Lowest stack CPU' },
  { key: 'stack_mem_max_mib', fallbackKey: 'gw_mem_max_mib', title: 'Lowest stack memory' },
]

const rate = computed(() => offeredRate(props.runs))

const tiles = computed(() =>
  TILES.flatMap((t) => {
    const m =
      props.metrics.find((x) => x.key === t.key && props.runs.some((r) => typeof r.median?.[x.key] === 'number')) ||
      props.metrics.find((x) => x.key === t.fallbackKey)
    if (!m) return []
    let best: Run | null = null
    for (const r of props.runs) {
      if (builtFromSource(r)) continue
      const v = r.median?.[m.key]
      if (typeof v !== 'number') continue
      const bv = best?.median?.[m.key] as number | undefined
      if (bv === undefined || (m.better === 'lower' ? v < bv : v > bv)) best = r
    }
    if (!best) return []
    return [{ ...t, metric: m, run: best, value: best.median[m.key] as number }]
  }),
)

const saturated = computed(() => props.runs.filter((r) => isSaturated(r, rate.value)))
</script>

<template>
  <div class="ogb-tk">
    <div v-for="t in tiles" :key="t.key" class="ogb-tk-tile" :style="{ '--accent': targetColor(t.run.target) }">
      <div class="ogb-tk-title">{{ t.title }} <span>{{ t.metric.hint }}</span></div>
      <div class="ogb-tk-name">
        <span class="ogb-dot" :style="{ background: targetColor(t.run.target) }" />
        {{ targetName(t.run.target) }}
        <span v-if="builtFromSource(t.run)" class="ogb-pill is-warn" title="Measured from a source build, not a pinned image">source build</span>
      </div>
      <div class="ogb-tk-value ogb-mono">{{ fmtMetric(t.value, t.metric.unit) }}</div>
    </div>
    <div v-if="saturated.length" class="ogb-tk-tile is-bad">
      <div class="ogb-tk-title">Could not keep up <span>at {{ offeredLoadLabel(props.runs) }}</span></div>
      <div class="ogb-tk-name">
        <template v-for="(r, i) in saturated" :key="r.run">
          <span class="ogb-dot" :style="{ background: targetColor(r.target) }" />{{ targetName(r.target) }}<template v-if="i < saturated.length - 1">, </template>
        </template>
      </div>
      <div class="ogb-tk-value ogb-mono">
        <template v-if="loadUnit(props.runs) === 'VUs'">SLO missed</template>
        <template v-else>{{ fmtMetric(saturated[0].median.achieved_rps, 'req/s') }} req/s</template>
      </div>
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
.ogb-tk-tile.is-bad {
  --accent: var(--ogb-bad);
  background: rgba(255, 107, 107, 0.05);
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
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
  font-size: 16px;
  font-weight: 700;
  color: var(--ogb-text);
}
.ogb-tk-name .ogb-pill {
  font-size: 10.5px;
  padding: 1px 7px;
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
