// One place for the numbers -> display formatting and target identity, so the
// leaderboard, the cards and the tables never disagree about a colour or a
// rounding rule.

export interface Run {
  run: string
  scenario: string
  profile: string
  target: string
  base_target?: string
  tier?: 'governance' | 'relay' | string
  extended?: Record<string, number | null>
  target_provenance: {
    image: string
    digest: string
    pinned: boolean
    version: string
    local_build?: boolean
    built_from_source: boolean
  }
  repetitions: number
  started_utc: string
  finished_utc: string
  /** null for a stepped ramp: its result is `extended.best_step_target`. */
  slo_passed: boolean | null
  k6_exit_code: number | null
  k6_exit_codes?: Array<number | null>
  harness: { commit: string; branch: string; dirty: boolean }
  host: {
    hostname: string
    cpu_model: string
    cpu_topology?: Array<Record<string, string | number>>
    cpu_governors?: string[]
    logical_cpus: number | null
    mem_total_mib: number | null
    kernel: string
    docker: string
  }
  limits: {
    replicas: number
    gateway_cpus: number
    gateway_mem_mib: number
    gateway_cpuset: string
  }
  profile_values: Record<string, string>
  params: Record<string, string>
  load_unit?: string
  load_target?: number | null
  median: Record<string, number | null>
  spread: Record<string, { min: number; max: number; n: number }>
  per_repetition: Array<Record<string, number | null>>
  overhead_source: string
  ingress_mode?: 'translated' | 'passthrough'
  methodology_note: string[]
}

export interface MetricDef {
  key: string
  label: string
  unit: string
  better: 'higher' | 'lower'
  /** Plain-language explanation shown under the label. */
  hint?: string
}

// Short display names, used everywhere a gateway is named, so the table, the
// charts and the Gateways page never disagree.
const TARGET_NAMES: Record<string, string> = {
  einfachllm: 'einfachllm',
  litellm: 'LiteLLM',
  bifrost: 'Bifrost',
  kong: 'Kong',
  'new-api': 'New API',
  portkey: 'Portkey',
  gomodel: 'GoModel',
  agentgateway: 'agentgateway',
}

export function targetName(target: string): string {
  if (TARGET_NAMES[target]) return TARGET_NAMES[target]
  const m = target.match(/^(.+) \((relay|governance)\)$/)
  if (m && TARGET_NAMES[m[1]]) return `${TARGET_NAMES[m[1]]} (${m[2]})`
  return target
}

// Plain names for the test scenarios. Unknown scenarios fall back to their id.
const SCENARIO_NAMES: Record<string, string> = {
  '00-baseline-fake': 'Rig floor baseline (direct fake-llm)',
  '01-chat-nonstream': 'Chat completions, no streaming',
  '02-chat-stream': 'Chat completions, SSE streaming',
  '03-ramp-to-break': 'Capacity ramp (knee of curve)',
  '04-agentic-payloads': 'Agentic 64 KiB + 24 tool schemas',
  '05-soak': 'Endurance soak (1h drift)',
  '06-multi-tenant': 'Multi-tenant virtual keys & DB audit',
  '07-rate-limits': 'Governance rate-limit accuracy',
  '08-messages-nonstream': 'Anthropic Messages, no streaming',
  '09-messages-stream': 'Anthropic Messages, SSE streaming',
  '10-responses-nonstream': 'OpenAI Responses API, no streaming',
  '11-responses-stream': 'OpenAI Responses API, SSE streaming',
  '12-failover-chaos': 'Upstream chaos & automatic failover',
  '13-chat-stream-concurrency': 'Streamed chat, concurrent streams',
  '14-budget-limits': 'Budget + rate limit, classified 429s (einfachllm)',
  '15-team-budget': 'Shared team budget, overspend (einfachllm)',
  '16-sink-capacity': 'Async usage-sink capacity (einfachllm)',
}

export function scenarioName(scenario: string): string {
  const id = scenario.replace(/\.js$/, '')
  return SCENARIO_NAMES[id] || id
}

/** Label for a scenario cell tab, disambiguating profile when a scenario appears more than once. */
export function cellLabel(
  cell: { scenario: string; profile: string },
  allCells: Array<{ scenario: string; profile: string }>,
): string {
  const base = scenarioName(cell.scenario)
  const dup = allCells.filter((c) => c.scenario === cell.scenario).length > 1
  return dup ? `${base} · ${cell.profile}` : base
}

const SCENARIO_SHORT_NAMES: Record<string, string> = {
  '00-baseline-fake': 'Baseline',
  '01-chat-nonstream': 'Chat',
  '02-chat-stream': 'Chat SSE',
  '03-ramp-to-break': 'Ramp',
  '04-agentic-payloads': 'Agentic',
  '05-soak': 'Soak',
  '06-multi-tenant': 'Multi-tenant',
  '07-rate-limits': 'Rate limits',
  '08-messages-nonstream': 'Messages',
  '09-messages-stream': 'Messages SSE',
  '10-responses-nonstream': 'Responses',
  '11-responses-stream': 'Responses SSE',
  '12-failover-chaos': 'Failover',
  '13-chat-stream-concurrency': 'Concurrency',
  '14-budget-limits': 'Budget',
  '15-team-budget': 'Team budget',
  '16-sink-capacity': 'Sink',
}

export function scenarioShortName(scenario: string): { code: string; name: string } {
  const id = scenario.replace(/\.js$/, '')
  const m = id.match(/^(\d+)-(.+)$/)
  const code = m ? m[1] : ''
  const name = SCENARIO_SHORT_NAMES[id] || (m ? m[2] : id)
  return { code, name }
}

export type Tier = 'governance' | 'relay' | 'all'

/** Available tier tabs for a cell. Only returns multiple tabs when both tiers are present. */
export function availableTiers(runs: Run[]): Tier[] {
  const hasGov = runs.some((r) => r.tier === 'governance')
  const hasRelay = runs.some((r) => r.tier === 'relay')
  if (hasGov && hasRelay) return ['governance', 'relay', 'all']
  return ['all']
}

/** Default tier: compare Governance apples-to-apples when both tiers are present. */
export function defaultTier(runs: Run[]): Tier {
  const tiers = availableTiers(runs)
  return tiers.includes('governance') ? 'governance' : 'all'
}

export function filterByTier(runs: Run[], tier: Tier): Run[] {
  return tier === 'all' ? runs : runs.filter((r) => r.tier === tier)
}

// Colour by target, stable across every view. Two targets with the same hue
// would make the charts lie about which line is which.
const TARGET_COLORS: Record<string, string> = {
  einfachllm: '#4d9cff',
  litellm: '#3ddc97',
  bifrost: '#ffb454',
  kong: '#c792ea',
  'new-api': '#ff6b6b',
  portkey: '#64d8cb',
  gomodel: '#e5c07b',
  agentgateway: '#8fb6ff',
}

export function targetColor(target: string): string {
  if (TARGET_COLORS[target]) return TARGET_COLORS[target]
  // Deterministic fallback: the same unknown target always gets the same hue.
  let h = 0
  for (const ch of target) h = (h * 31 + ch.charCodeAt(0)) % 360
  return `hsl(${h} 70% 62%)`
}

export function fmtNum(v: number | null | undefined, digits = 2): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '–'
  if (digits === 0) return Math.round(v).toLocaleString('en-US')
  if (v !== 0 && Math.abs(v) < 0.01) return v.toExponential(1)
  if (Math.abs(v) >= 1000) return v.toLocaleString('en-US', { maximumFractionDigits: 0 })
  return v.toFixed(digits).replace(/\.?0+$/, '') || '0'
}

export function fmtMetric(v: number | null | undefined, unit: string, digits = 2): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '–'
  // A percentage keeps its two decimals even when it is exactly zero: "0%"
  // reads as "not measured", "0.00%" reads as "no errors", and those are very
  // different claims for a benchmark to make.
  if (unit === '%') return `${((v <= 1 ? v * 100 : v)).toFixed(2)}%`
  if (unit === 'ms') return `${fmtNum(v, v < 10 ? 2 : 1)} ms`
  if (unit === 'req/s') return `${fmtNum(v, 1)}`
  if (unit === 'req/s/%') return `${fmtNum(v, 1)}`
  if (unit === 'MiB') return `${fmtNum(v, 1)} MiB`
  return fmtNum(v, digits)
}

/** How good a value is for a metric, as a 0..1 score (1 = best in the set). */
export function scoreFor(value: number | null, values: Array<number | null>, better: 'higher' | 'lower'): number {
  const nums = values.filter((v): v is number => typeof v === 'number' && !Number.isNaN(v))
  if (value === null || typeof value !== 'number' || nums.length < 2) return 0.5
  const lo = Math.min(...nums)
  const hi = Math.max(...nums)
  if (hi === lo) return 1
  const t = (value - lo) / (hi - lo)
  return better === 'higher' ? t : 1 - t
}

export function relativeTo(value: number | null, best: number | null): string {
  if (value === null || best === null || best === 0) return ''
  const r = value / best
  if (r === 1) return 'best'
  if (r < 1) return `${fmtNum((1 - r) * 100, 0)}% below`
  return `${fmtNum(r, 1)}×`
}

export const BEST_STEP_METRIC: MetricDef = {
  key: 'best_step_target',
  label: 'Max sustainable',
  unit: 'req/s',
  better: 'higher',
  hint: 'highest step within SLO',
}

/** Read a metric from run.median, falling back to run.extended (e.g. best_step_target). */
export function metricValue(run: Run, key: string): number | null {
  const v = run.median?.[key] ?? run.extended?.[key]
  return typeof v === 'number' && !Number.isNaN(v) ? v : null
}

/** True when any run in the set records a stepped-ramp sustainable ceiling. */
export function hasRampMetric(runs: Run[]): boolean {
  return runs.some((r) => typeof r.extended?.best_step_target === 'number')
}

/** Prepend Max sustainable rate on stepped ramp scenarios so it leads the table and chart. */
export function metricsForRuns(baseMetrics: MetricDef[], runs: Run[]): MetricDef[] {
  if (!hasRampMetric(runs)) return baseMetrics
  if (baseMetrics.some((m) => m.key === BEST_STEP_METRIC.key)) return baseMetrics
  return [BEST_STEP_METRIC, ...baseMetrics]
}

export function bestBy(runs: Run[], metric: MetricDef): number | null {
  // A source build is not a published artifact (METHODOLOGY.md rule 1), so it
  // must never set the "best" value for a column.
  const vals = runs
    .filter((r) => !builtFromSource(r))
    .map((r) => metricValue(r, metric.key))
    .filter((v): v is number => v !== null)
  if (!vals.length) return null
  return metric.better === 'higher' ? Math.max(...vals) : Math.min(...vals)
}

// The scenario's default arrival rate (scenarios/01-chat-nonstream.js). A run
// records RATE in its params only when it overrode the default.
const DEFAULT_RATE = 200

// The scenario's load unit. Rate scenarios offer a constant arrival rate; the
// concurrency scenario holds a fixed number of streams open instead. A run
// records it, so the page never reads a stream count as req/s.
export function loadUnit(runs: Run[]): string {
  return runs.find((x) => x.load_unit)?.load_unit || 'req/s'
}

/** True when the run set is a stepped ramp rather than a fixed-rate scenario. */
export function isRampScenario(runs: Run[]): boolean {
  return (
    hasRampMetric(runs) ||
    runs.some((x) => x.load_target == null && !!(x.params?.START_RATE || x.params?.STEPS))
  )
}

/** The load the generator offered: req/s, or a stream count for VUs. */
export function offeredRate(runs: Run[]): number {
  const run = runs.find((x) => typeof x.load_target === 'number') || runs.find((x) => x.params?.RATE)
  const n = Number(run?.load_target ?? run?.params?.RATE)
  if (Number.isFinite(n) && n > 0) return n
  return loadUnit(runs) === 'VUs' ? 0 : DEFAULT_RATE
}

/** Human-readable offered load, e.g. `200 req/s`, `100 streams`, or `ramp 500 → 7,500 req/s`. */
export function offeredLoadLabel(runs: Run[]): string {
  if (isRampScenario(runs)) {
    const run = runs.find((x) => x.params?.START_RATE || x.params?.STEPS) || runs[0]
    const start = Number(run?.params?.START_RATE) || 100
    const step = Number(run?.params?.STEP_RATE) || 100
    const steps = Number(run?.params?.STEPS) || 10
    const peak = start + Math.max(0, steps - 1) * step
    return `ramp ${fmtNum(start, 0)} → ${fmtNum(peak, 0)} req/s`
  }
  const n = offeredRate(runs)
  return loadUnit(runs) === 'VUs' ? `${n} streams` : `${n} req/s`
}

/**
 * A target saturated when it could not hold the offered load: for a rate
 * scenario that is delivering less than 90% of the offered rate; for a
 * closed-loop concurrency scenario there is no rate to fall short of, so the
 * run's SLO outcome is the signal; for a stepped ramp (`slo_passed` is null, in
 * either unit) it is failing even the first step (no `best_step_target`).
 */
export function isSaturated(run: Run, rate: number): boolean {
  if (run.slo_passed === null) return typeof run.extended?.best_step_target !== 'number'
  if ((run.load_unit || 'req/s') === 'VUs') return run.slo_passed === false
  if (run.load_target == null && (run.params?.START_RATE || run.scenario?.includes('ramp'))) {
    return typeof run.extended?.best_step_target !== 'number'
  }
  const got = run.median?.achieved_rps
  return typeof got === 'number' && got < rate * 0.9
}

export function builtFromSource(run: Run): boolean {
  return !!run.target_provenance?.built_from_source
}

/** Absolute URL of a published raw file (served as a static file, not a page). */
export function rawUrl(path: string): string {
  const base = import.meta.env.BASE_URL || '/'
  return `${base}raw/${path}`.replace(/\/+/g, '/')
}
