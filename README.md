# Open Gateway Bench

A reproducible load-test harness for AI gateways, the results it produces, and
a website that publishes them: **https://einfachllm.github.io/opengatewaybench/**

Every target is a published image pinned by digest, every run records the
commit, the image digest, the host and the resource limits Docker actually
applied, and every report is generated from raw k6 output that is stored next
to it. The rules that keep a comparison honest are in
[`METHODOLOGY.md`](METHODOLOGY.md); what changed, and when, is in
[`CHANGELOG.md`](CHANGELOG.md), and what is measured or still open is in
[`BACKLOG.md`](BACKLOG.md).

**Status:** Eight configured targets (`einfachllm`, `litellm`, `bifrost`, `kong`, `new-api`, `portkey`, `gomodel`, `agentgateway`), **5 core scenarios** (`00` rig baseline, `01` chat non-stream, `02` chat SSE stream, `03` capacity ramp, `04` 64 KiB + 24-tool agentic payloads), and **12 extended scenarios** (`scenarios/extended/05..16`: soak, multi-tenant DB audit, rate limits, Anthropic Messages, OpenAI Responses, chaos failover, streamed concurrency, and three einfachllm-only budget/sink-capacity scenarios `14..16`). Campaigns enforce strict **`relay`** (zero per-request DB writes) or **`governance`** (Postgres usage metadata, no prompt-body logging) tiers.

## Quick start

Requirements: Docker Engine with the compose v2 plugin, `bash`, `curl`,
`python3` (3.8+). k6 and `oha` run as containers; nothing is installed on the host.

```bash
git clone https://github.com/einfachllm/opengatewaybench
cd opengatewaybench

./run.sh check  -p small -t einfachllm     # verify host, cores, and memory caps
./run.sh build  -t einfachllm              # pull pinned target image, build fake-llm

# Run strict interleaved, randomized 3-round campaigns with Scenario 00 floor:
./run.sh campaign 01 02 03 -m relay      -p small --repeat 3 --with-baseline
./run.sh campaign 01 02 03 -m governance -p small --repeat 3 --with-baseline

# Or run individual core / extended scenarios:
./run.sh run 01 -p small -t litellm --mode relay --repeat 3
./run.sh run 03 -p small -t einfachllm -g native
./run.sh run 06 -p small -t einfachllm --repeat 3

./run.sh publish                           # publish every run under results/ (see below)
```

Each run leaves `results/<profile>/<target>/<UTC time>_<scenario>_<target>_<profile>/`
with `report.md`, `figures.json` (including net gateway latency `Δp50`/`Δp99`,
CPU efficiency `req/s/%`, cold-start ms, idle/peak memory, and DB token loss),
and one directory per repetition. Use `./run.sh compare A B` for an A/B diff.

## Targets

| target | image | key | gateway budget |
|---|---|---|---|
| `einfachllm` | `ghcr.io/einfachllm/einfachllm@sha256:6d6bfe08…` (v0.5.0) | `POST /admin/keys` | profile (`512m`) |
| `litellm` | `litellm/litellm@sha256:985c86ad…` (v1.115.0) | `POST /key/generate` | `LITELLM_MEM` (`5g`) |
| `bifrost` | `maximhq/bifrost@sha256:1d0a243b…` (v2.9.2 OSS) | static virtual key in `config.json` | `BIFROST_MEM` (`512m`) |
| `kong` | `kong@sha256:f39e2df1b00f…` (3.9.5 OSS) | static HS256 JWT | `KONG_MEM` (`1g`) |
| `new-api` | `calciumion/new-api@sha256:23e75ce025da…` (v1.0.0-rc.53) | Admin API seed | `NEWAPI_MEM` (`1g`) |
| `portkey` | `portkeyai/gateway@sha256:97f094d9…` (v1.15.2 OSS) | none (no inbound auth in OSS) | `PORTKEY_MEM` (`512m`) |
| `gomodel` | `enterpilot/gomodel@sha256:c9117cf5…` (v0.2.14) | `POST /admin/auth-keys` | profile (`512m`) |
| `agentgateway` | `cr.agentgateway.dev/agentgateway@sha256:d6298255…` (v1.8.1) | static virtual key in `config.yaml` | `AGENTGATEWAY_MEM` (`512m`) |

Every target carries its own memory default because a runtime that does not fit
the `small` profile's 512 MiB relay budget would be measured as an OOM kill
rather than as a gateway. `./run.sh check` validates the target's actual cap
(`TARGET_MEM_VAR`) against host RAM, and `meta.json` records the limits Docker
applied; read the applied values when comparing.

Each target's directory also carries a `NOTES.md` describing what it is, which
controls its build enforces, what is not available, and any deviation from its
default setup.

A target is a directory under `targets/`: a `compose.yaml` that defines the
service `gateway` on port 8000, and a `target.sh` with the hooks the driver
needs (`TARGET_HEALTH_PATH`, `target_build`, `target_mint_key`,
`target_version`, optional `target_pre_up`). See
[`METHODOLOGY.md`](METHODOLOGY.md#adding-a-target).

## The website

`site/` is a VitePress site published to GitHub Pages at
<https://einfachllm.github.io/opengatewaybench/>. It renders the performance
results, the methodology, and the raw run directories.

The dataset is generated, never hand-written: `./run.sh publish` runs
`tools/publish.py` over the result directories, which

- writes `site/public/data/dataset.json` — the numbers the page shows,
- copies each run's curated raw artifacts into `site/public/raw/` (logs
  truncated to their last 400 lines, with the truncation recorded), and
- **refuses runs that are not publishable** under `METHODOLOGY.md`: a missing
  summary or `meta.json`, an interrupted repetition, no recorded git commit, a
  version line that says the image was built locally (`local build` /
  `built from this checkout`) even when Docker recorded a content digest, or a
  repetition set whose replicas ran different image digests or version lines.
  Excluded runs are listed with their reason on the raw-data page instead of
  being averaged in.

`publish` keeps only the scenarios it was given. With no arguments it uses
every run that still has a `report.md` under `results/`, and it prunes every
`site/public/data/<scenario>/*.json` and every raw run directory that is not
part of that set. Because `site/public/raw/` holds a run's `report.md` and
`figures.json` too, a cell whose `results/` directory is gone (for example the
older `08-messages-nonstream` runs) can still be kept by passing its raw
directories as inputs in the same call:

```bash
./run.sh publish                           # every run under results/
./run.sh publish site/public/raw/20261203T09*_08-messages-nonstream_* \
                 results/small/einfachllm/<run-dir> ...   # explicit set
```

A raw-only cell is not republished automatically: verify with
`python3 tools/publish.py /tmp/check <dirs>` before touching the site.

Because the data is imported at build time, the pages are statically rendered: a
reader without JavaScript still sees the numbers, and a missing dataset fails the
site build instead of shipping an empty page.

Run it locally with:

```bash
cd site
npm install
npm run dev      # http://localhost:5173/opengatewaybench/
npm run build    # static output in site/.vitepress/dist
```

## What this is not

- Not a vendor scoreboard. A result describes one published image under one
  profile on one machine; the raw artifacts are there so a different setup can
  be measured.
- Not a feature comparison. The site publishes performance results, not a
  functionality matrix. What a target's build does not offer is written down in
  its `NOTES.md`, and the published numbers never score it as if it cost
  nothing.
- Not a substitute for your own workload. The upstream is a deterministic fake
  and the prompts are fixed. The benchmark measures non-streamed and SSE
  streaming chat, Anthropic Messages and OpenAI Responses; scenarios 14..16 are
  einfachllm-only because they exercise tenancy, budgets and the async usage
  sink rather than a cross-target relay path.

## Layout

```
run.sh              the driver: check, build, up, run, suite, report,
                    compare, index, chart, publish
compose.yaml        postgres + fake-llm (+ k6), shared by every target
profiles/*.env      resource profiles: cores, CPU quota, memory per service
scenarios/          k6 scenarios and their shared helpers
fake-llm/           the deterministic fake upstream (OpenAI chat + Responses, Anthropic messages)
targets/<name>/     one gateway: compose service, config, target.sh, NOTES.md
tools/report.py     reports, medians over repetitions, A/B comparison
tools/charts.py     result index and SVG charts
tools/native_gen.py the native (oha) generator for high rates
tools/publish.py    run directories -> the website's dataset and raw tree
site/               the VitePress site published to GitHub Pages
METHODOLOGY.md      the rules a result must satisfy
CHANGELOG.md        what changed in the harness, targets and dataset
BACKLOG.md          what is measured, stale, never run, and still open
```

## License

MIT, see [`LICENSE`](LICENSE).
