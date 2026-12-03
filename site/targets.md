---
title: Gateways
---

<script setup>
import targetDoc from './public/data/targets.json'
import { targetColor, targetName } from './.vitepress/theme/lib'

const targets = Object.entries(targetDoc.targets || {})
  .map(([key, t]) => ({ key, ...t }))
  .sort((a, b) => a.key.localeCompare(b.key))
</script>

# Gateways

The gateways in this benchmark, as measured.

<div class="ogb-gw">
  <a
    v-for="t in targets"
    :key="t.key"
    class="ogb-gw-card no-icon"
    :href="t.url || undefined"
    target="_blank"
    rel="noopener"
    :style="{ '--accent': targetColor(t.key) }"
  >
    <div class="ogb-gw-head">
      <span class="ogb-dot" :style="{ background: targetColor(t.key) }" />
      <strong>{{ targetName(t.key) }}</strong>
      <span class="ogb-gw-ver ogb-mono">{{ t.version }}</span>
    </div>
    <p>{{ t.one_liner }}</p>
    <div class="ogb-gw-meta">{{ t.language }}<template v-if="t.license"> · {{ t.license }}</template></div>
    <div class="ogb-gw-meta" v-if="t.capabilities?.prompt_retention">
      Prompt retention:
      <span :class="t.capabilities.prompt_retention === 'available' ? 'ogb-ret-on' : 'ogb-ret-off'">
        {{ t.capabilities.prompt_retention === 'available' ? 'on (30 days)' : 'not available' }}
      </span>
    </div>
  </a>
</div>

<p class="ogb-hint">Setup notes per gateway are in its <code>NOTES.md</code> in the <a href="https://github.com/einfachllm/opengatewaybench/tree/main/targets" target="_blank" rel="noopener">repository</a>.</p>

<style scoped>
.ogb-gw {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));
  gap: 12px;
  margin: 20px 0;
}
.ogb-gw-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-top: 2px solid var(--accent);
  border-radius: var(--ogb-radius-sm);
  padding: 14px 16px;
  color: var(--ogb-text) !important;
  text-decoration: none !important;
  transition: border-color 0.15s;
}
.ogb-gw-card:hover {
  border-color: var(--accent);
}
.ogb-gw-head {
  display: flex;
  align-items: center;
  gap: 8px;
}
.ogb-gw-ver {
  margin-left: auto;
  font-size: 11.5px;
  color: var(--ogb-text-faint);
}
.ogb-gw-card p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--ogb-text-dim);
}
.ogb-gw-meta {
  margin-top: auto;
  font-size: 12px;
  color: var(--ogb-text-faint);
}
.ogb-ret-on {
  color: var(--ogb-good);
  font-weight: 600;
}
.ogb-ret-off {
  color: var(--ogb-text-dim);
}
</style>
