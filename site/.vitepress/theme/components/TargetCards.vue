<script setup lang="ts">
// The detail card is where a number stops being a score and becomes a claim:
// what image, what host, what limits, what repetition spread. Everything a
// reader needs to challenge the result without opening the raw directory.
import { computed, ref } from 'vue'
import { type Run, fmtNum, targetColor, fmtMetric } from '../lib'

const props = defineProps<{ runs: Run[]; metrics?: Array<{ key: string; label: string; unit: string }> }>()

const expanded = ref<string | null>(null)
// Raw artifacts ship next to the site, so a reader can open the k6 summary
// behind a number without cloning anything.
const baseUrl = import.meta.env.BASE_URL || '/'


function toggle(target: string) {
  expanded.value = expanded.value === target ? null : target
}

const sorted = computed(() =>
  [...props.runs].sort((a, b) => a.target.localeCompare(b.target)),
)

function spreadText(run: Run, key: string, unit: string): string {
  const s = run.spread?.[key]
  if (!s || s.n < 2) return ''
  return `${fmtMetric(s.min, unit)} – ${fmtMetric(s.max, unit)} over ${s.n} reps`
}

function hostLine(run: Run): string {
  const h = run.host
  const parts = [
    h.cpu_model,
    h.logical_cpus ? `${h.logical_cpus} CPUs` : null,
    h.mem_total_mib ? `${Math.round(h.mem_total_mib / 1024)} GiB` : null,
  ].filter(Boolean)
  return parts.join(' · ')
}
</script>

<template>
  <div class="ogb-cards">
    <article
      v-for="run in sorted"
      :key="run.run"
      class="ogb-tcard"
      :style="{ '--accent': targetColor(run.target) }"
    >
      <header class="ogb-tcard-head">
        <div class="ogb-tcard-title">
          <span class="ogb-dot" :style="{ background: targetColor(run.target) }" />
          <h4>{{ run.target }}</h4>
          <span v-if="!run.slo_passed" class="ogb-pill is-warn">SLO miss</span>
          <span v-if="run.target_provenance?.built_from_source" class="ogb-pill is-muted">
            built from source
          </span>
        </div>
        <p class="ogb-tcard-ver ogb-mono">{{ run.target_provenance?.version || 'version not recorded' }}</p>
      </header>

      <dl class="ogb-kv">
        <div v-if="run.target_provenance?.digest">
          <dt>Image digest</dt>
          <dd class="ogb-mono ogb-ellipsis" :title="run.target_provenance.digest">
            {{ run.target_provenance.digest.slice(0, 26) }}…
          </dd>
        </div>
        <div>
          <dt>Repetitions</dt>
          <dd class="ogb-mono">{{ run.repetitions }}</dd>
        </div>
        <div>
          <dt>Limits</dt>
          <dd class="ogb-mono">
            {{ run.limits.gateway_cpus }} CPU / {{ run.limits.gateway_mem_mib }} MiB<span
              v-if="run.limits.replicas > 1"
              > × {{ run.limits.replicas }}</span
            >
          </dd>
        </div>
        <div>
          <dt>Harness commit</dt>
          <dd class="ogb-mono">
            {{ run.harness.commit ? run.harness.commit.slice(0, 8) : 'not recorded'
            }}<span v-if="run.harness.dirty" class="ogb-dirty"> · dirty</span>
          </dd>
        </div>
        <div class="ogb-kv-wide">
          <dt>Host</dt>
          <dd class="ogb-mono">{{ hostLine(run) }}</dd>
        </div>
      </dl>

      <div class="ogb-tcard-medians" v-if="metrics?.length">
        <div v-for="m in metrics" :key="m.key" class="ogb-med">
          <span class="ogb-med-label">{{ m.label }}</span>
          <span class="ogb-med-value ogb-mono">
            {{ fmtMetric(run.median?.[m.key] ?? null, m.unit) }}
          </span>
          <span v-if="spreadText(run, m.key, m.unit)" class="ogb-med-spread">
            {{ spreadText(run, m.key, m.unit) }}
          </span>
        </div>
      </div>

      <div class="ogb-tcard-foot">
        <span class="ogb-hint">Overhead: {{ run.overhead_source }}</span>
        <div class="ogb-tcard-actions">
          <a
            class="ogb-more"
            :href="`${baseUrl}raw/${run.run}/report.md`"
            target="_blank"
            rel="noopener"
            title="The run's own report, as the harness wrote it"
            >Raw report</a
          >
          <button class="ogb-more" @click="toggle(run.target)">
            {{ expanded === run.target ? 'Less' : 'Provenance' }}
          </button>
        </div>
      </div>

      <div v-if="expanded === run.target" class="ogb-tcard-more">
        <dl class="ogb-kv">
          <div class="ogb-kv-wide">
            <dt>Run directory</dt>
            <dd class="ogb-mono ogb-ellipsis">{{ run.run }}</dd>
          </div>
          <div>
            <dt>Started (UTC)</dt>
            <dd class="ogb-mono">{{ run.started_utc }}</dd>
          </div>
          <div>
            <dt>Finished (UTC)</dt>
            <dd class="ogb-mono">{{ run.finished_utc }}</dd>
          </div>
          <div>
            <dt>Kernel</dt>
            <dd class="ogb-mono">{{ run.host.kernel }}</dd>
          </div>
          <div>
            <dt>Docker</dt>
            <dd class="ogb-mono">{{ run.host.docker }}</dd>
          </div>
          <div class="ogb-kv-wide">
            <dt>Profile values</dt>
            <dd class="ogb-mono ogb-profile">
              <span v-for="(v, k) in run.profile_values" :key="k" class="ogb-prof-pair">
                {{ k }}={{ v }}
              </span>
            </dd>
          </div>
        </dl>
        <ul v-if="run.methodology_note?.length" class="ogb-notes">
          <li v-for="n in run.methodology_note" :key="n">{{ n }}</li>
        </ul>
      </div>
    </article>
  </div>
</template>

<style scoped>
.ogb-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 16px;
  margin: 24px 0;
}
.ogb-tcard {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-top: 2px solid var(--accent);
  border-radius: var(--ogb-radius);
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
}
.ogb-tcard-head {
  margin-bottom: 14px;
}
.ogb-tcard-title {
  display: flex;
  align-items: center;
  gap: 9px;
  flex-wrap: wrap;
}
.ogb-tcard-title h4 {
  margin: 0;
  font-size: 16px;
  letter-spacing: -0.01em;
}
.ogb-tcard-ver {
  margin: 7px 0 0;
  font-size: 11.5px;
  color: var(--ogb-text-faint);
  line-height: 1.45;
}
.ogb-kv {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px 14px;
  margin: 0 0 14px;
}
.ogb-kv > div {
  min-width: 0;
}
.ogb-kv-wide {
  grid-column: 1 / -1;
}
.ogb-kv dt {
  font-size: 10px;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--ogb-text-faint);
  margin-bottom: 2px;
  font-weight: 600;
}
.ogb-kv dd {
  margin: 0;
  font-size: 12.5px;
  color: var(--ogb-text-dim);
}
.ogb-ellipsis {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.ogb-dirty {
  color: var(--ogb-warn);
}

.ogb-tcard-medians {
  border-top: 1px solid var(--ogb-border-soft);
  padding-top: 12px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px 14px;
  margin-bottom: 12px;
}
.ogb-med {
  display: flex;
  flex-direction: column;
  gap: 1px;
}
.ogb-med-label {
  font-size: 10px;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--ogb-text-faint);
  font-weight: 600;
}
.ogb-med-value {
  font-size: 14px;
  font-weight: 650;
  color: var(--ogb-text);
}
.ogb-med-spread {
  font-size: 10.5px;
  color: var(--ogb-text-faint);
  font-family: var(--ogb-mono);
}

.ogb-tcard-foot {
  margin-top: auto;
  padding-top: 12px;
  border-top: 1px solid var(--ogb-border-soft);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}
.ogb-tcard-foot .ogb-hint {
  font-size: 11px;
  line-height: 1.45;
}
.ogb-tcard-actions {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.ogb-more {
  background: transparent;
  border: 1px solid var(--ogb-border);
  color: var(--ogb-text-dim);
  font-size: 11px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 999px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.15s;
  text-decoration: none !important;
}
.ogb-more:hover {
  color: var(--ogb-text);
  border-color: var(--ogb-accent);
}

.ogb-tcard-more {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px dashed var(--ogb-border);
}
.ogb-profile {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 10px;
  font-size: 11px !important;
}
.ogb-prof-pair {
  color: var(--ogb-text-faint);
}
.ogb-notes {
  margin: 10px 0 0;
  padding-left: 18px;
  font-size: 11.5px;
  color: var(--ogb-warn);
  line-height: 1.55;
}
.ogb-notes li {
  margin: 4px 0;
}
</style>
