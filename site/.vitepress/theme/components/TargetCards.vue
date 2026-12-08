<script setup lang="ts">
// One card per run: what exactly was measured and where its raw files are.
// Details stay collapsed (native <details>, works without JavaScript).
import { computed } from 'vue'
import { type Run, type MetricDef, targetColor, targetName, fmtMetric, offeredRate, isSaturated, builtFromSource, rawUrl } from '../lib'

const props = defineProps<{ runs: Run[]; metrics: MetricDef[] }>()

const rate = computed(() => offeredRate(props.runs))
const sorted = computed(() => [...props.runs].sort((a, b) => a.target.localeCompare(b.target)))

// The spread is shown for latency only: it is what varies between repetitions.
const SPREAD_KEYS = ['p50_ms', 'p99_ms']
const spreadMetrics = computed(() => props.metrics.filter((m) => SPREAD_KEYS.includes(m.key)))

function spread(run: Run, m: MetricDef): string {
  const s = run.spread?.[m.key]
  if (!s || s.n < 2) return '–'
  return `${fmtMetric(s.min, m.unit)} – ${fmtMetric(s.max, m.unit)}`
}

function host(run: Run): string {
  const h = run.host || ({} as Run['host'])
  return [h.cpu_model, h.logical_cpus && `${h.logical_cpus} CPUs`, h.mem_total_mib && `${Math.round(h.mem_total_mib / 1024)} GiB`]
    .filter(Boolean)
    .join(' · ')
}
</script>

<template>
  <div class="ogb-cards">
    <article v-for="run in sorted" :key="run.run" class="ogb-tcard" :style="{ '--accent': targetColor(run.target) }">
      <header class="ogb-tcard-title">
        <span class="ogb-dot" :style="{ background: targetColor(run.target) }" />
        <h3>{{ targetName(run.target) }}</h3>
        <span v-if="run.tier" class="ogb-tag" :class="run.tier === 'governance' ? 'is-gov' : 'is-relay'"
          :title="run.tier === 'governance'
            ? 'G — governance tier: virtual-key auth + per-request usage/spend persistence'
            : 'R — relay tier: no per-request database writes'"
        >{{ run.tier === 'governance' ? 'G' : 'R' }}</span>
        <span v-if="run.ingress_mode === 'translated'" class="ogb-pill" title="Translates Anthropic Messages to the OpenAI upstream">translated</span>
        <span v-else-if="run.ingress_mode === 'passthrough'" class="ogb-pill is-muted" title="Relays the Anthropic Messages body unchanged">passthrough</span>
        <span v-if="isSaturated(run, rate)" class="ogb-pill is-bad">saturated</span>
        <span v-if="builtFromSource(run)" class="ogb-pill is-warn">source build</span>
      </header>
      <p class="ogb-tcard-ver">{{ run.target_provenance?.version || 'version not recorded' }}</p>

      <dl class="ogb-kv">
        <div v-for="m in spreadMetrics" :key="m.key">
          <dt>{{ m.label }} range</dt>
          <dd class="ogb-mono">{{ spread(run, m) }}</dd>
        </div>
        <div v-if="run.extended?.net_p99_ms != null">
          <dt>Net Δp99 (vs baseline)</dt>
          <dd class="ogb-mono">{{ fmtMetric(run.extended.net_p99_ms, 'ms') }}</dd>
        </div>
        <div v-if="run.extended?.cold_start_ms != null">
          <dt>Cold start</dt>
          <dd class="ogb-mono">{{ fmtMetric(run.extended.cold_start_ms, 'ms') }}</dd>
        </div>
        <div>
          <dt>Limits</dt>
          <dd class="ogb-mono">{{ run.limits?.gateway_cpus }} CPU · {{ run.limits?.gateway_mem_mib }} MiB</dd>
        </div>
        <div>
          <dt>Commit</dt>
          <dd class="ogb-mono">
            {{ run.harness?.commit ? run.harness.commit.slice(0, 8) : '–' }}<span v-if="run.harness?.dirty" class="ogb-warn-text"> dirty</span>
          </dd>
        </div>
      </dl>

      <details class="ogb-tcard-more">
        <summary>Provenance</summary>
        <dl class="ogb-kv">
          <div class="ogb-kv-wide" v-if="run.target_provenance?.image">
            <dt>Image</dt>
            <dd class="ogb-mono ogb-break">{{ run.target_provenance.image }}</dd>
          </div>
          <div class="ogb-kv-wide">
            <dt>Host</dt>
            <dd class="ogb-mono">{{ host(run) }}</dd>
          </div>
          <div class="ogb-kv-wide">
            <dt>Timing header</dt>
            <dd>{{ run.overhead_source || '–' }}</dd>
          </div>
          <div class="ogb-kv-wide">
            <dt>Run</dt>
            <dd class="ogb-mono ogb-break">{{ run.run }} · {{ run.started_utc }}</dd>
          </div>
        </dl>
        <ul v-if="run.methodology_note?.length" class="ogb-notes">
          <li v-for="n in run.methodology_note" :key="n">{{ n }}</li>
        </ul>
      </details>

      <footer class="ogb-tcard-foot">
        <a :href="rawUrl(`${run.run}/report.md`)" target="_blank" rel="noopener">Report</a>
        <a :href="rawUrl(`${run.run}/figures.json`)" target="_blank" rel="noopener">figures.json</a>
        <a :href="rawUrl(`${run.run}/r1/summary.json`)" target="_blank" rel="noopener">k6 summary</a>
      </footer>
    </article>
  </div>
</template>

<style scoped>
.ogb-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr));
  gap: 14px;
  margin: 20px 0;
}
.ogb-tcard {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-top: 2px solid var(--accent);
  border-radius: var(--ogb-radius-sm);
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.ogb-tcard-title {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.ogb-tcard-title h3 {
  margin: 0 !important;
  padding: 0 !important;
  border: 0 !important;
  font-size: 15px !important;
}
.ogb-tcard-ver {
  margin: 6px 0 12px !important;
  font-size: 12px !important;
  line-height: 1.45 !important;
  color: var(--ogb-text-faint);
}
.ogb-kv {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px 14px;
  margin: 0;
}
.ogb-kv > div {
  min-width: 0;
}
.ogb-kv-wide {
  grid-column: 1 / -1;
}
.ogb-kv dt {
  font-size: 11px;
  color: var(--ogb-text-faint);
  margin-bottom: 2px;
}
.ogb-kv dd {
  margin: 0;
  font-size: 12.5px;
  color: var(--ogb-text-dim);
}
.ogb-break {
  overflow-wrap: anywhere;
}
.ogb-warn-text {
  color: var(--ogb-warn);
}
.ogb-tcard-more {
  margin: 12px 0;
  font-size: 12.5px;
}
.ogb-tcard-more summary {
  cursor: pointer;
  color: var(--ogb-text-dim);
  font-weight: 600;
}
.ogb-tcard-more[open] summary {
  margin-bottom: 10px;
}
.ogb-notes {
  margin: 10px 0 0 !important;
  padding-left: 18px !important;
  font-size: 12px;
  color: var(--ogb-warn);
}
.ogb-tcard-foot {
  margin-top: auto;
  padding-top: 10px;
  border-top: 1px solid var(--ogb-border-soft);
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
  font-size: 12.5px;
}
</style>
