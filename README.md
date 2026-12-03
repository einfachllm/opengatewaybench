# Open Gateway Bench

A reproducible load-test harness for AI gateways, the results it produces, and
a website that publishes them: **https://einfachllm.github.io/opengatewaybench/**

Every target is a published image pinned by digest, every run records the
commit, the image digest, the host and the resource limits Docker actually
applied, and every report is generated from raw k6 output that is stored next
to it. The rules that keep a comparison honest are in
[`METHODOLOGY.md`](METHODOLOGY.md).

**Status:** Seven configured targets (`einfachllm`, `litellm`, `bifrost`, `kong`, `new-api`, `portkey`, `gomodel`) and 14 scenarios (`00` rig baseline through `13` streamed concurrency) covering OpenAI Chat Completions, Anthropic Messages, and OpenAI Responses APIs (both non-streaming and SSE streaming), stepped capacity sweeps (`03`), 64 KiB + 24-tool agentic payloads (`04`), 1h endurance soak (`05`), 200-key Zipf multi-tenancy with DB token reconciliation (`06`), rate-limit accuracy (`07`), and a closed-loop streamed-concurrency sweep (`13`, 10 → 100 open streams). Published cross-target datasets currently cover `01-chat-nonstream` and `08-messages-nonstream` on `small`.

## Quick start

Requirements: Docker Engine with the compose v2 plugin, `bash`, `curl`,
`python3` (3.8+). k6 and `oha` run as containers; nothing is installed on the host.

```bash
git clone https://github.com/einfachllm/opengatewaybench
cd opengatewaybench

./run.sh check  -p small -t einfachllm     # verify host, cores, and memory caps
./run.sh build  -t einfachllm              # pull pinned target image, build fake-llm

# Run an interleaved, randomized 3-round multi-target campaign with Scenario 00 floor:
./run.sh campaign 01 02 08 -p small --repeat 3 --with-baseline

# Or run individual scenarios / capability tiers (--mode relay vs --mode governance):
./run.sh run 01 -p small -t litellm --mode relay --repeat 3
./run.sh run 03 -p small -t einfachllm -g native
./run.sh run 06 -p small -t einfachllm --repeat 3

./run.sh publish                           # regenerate site/public/data and raw tree
```

Each run leaves `results/<profile>/<target>/<UTC time>_<scenario>_<target>_<profile>/`
with `report.md`, `figures.json` (including net gateway latency `Δp50`/`Δp99`,
CPU efficiency `req/s/%`, cold-start ms, idle/peak memory, and DB token loss),
and one directory per repetition. Use `./run.sh compare A B` for an A/B diff.

## Targets

| target | image | key | gateway budget |
|---|---|---|---|
| `einfachllm` | `ghcr.io/einfachllm/einfachllm@sha256:e09480c3…` (v0.3.0) | `POST /admin/keys` | profile (`512m`) |
| `litellm` | `litellm/litellm@sha256:7e26f198…` (v1.112.0) | `POST /key/generate` | `LITELLM_MEM` (`5g`) |
| `bifrost` | `maximhq/bifrost@sha256:5d36913f…` (v2.7.0 OSS) | static virtual key in `config.json` | `BIFROST_MEM` (`512m`) |
| `kong` | `kong@sha256:e9b87ddd0e60…` (3.9.5 OSS) | static HS256 JWT | `KONG_MEM` (`1g`) |
| `new-api` | `calciumion/new-api@sha256:3015ce453f9a…` (v1.0.0-rc.52) | Admin API seed | `NEWAPI_MEM` (`1g`) |
| `portkey` | `portkeyai/gateway@sha256:97f094d9…` (v1.15.2 OSS) | none (no inbound auth in OSS) | `PORTKEY_MEM` (`512m`) |
| `gomodel` | `enterpilot/gomodel@sha256:4ba44c41…` (v0.2.9) | `POST /admin/auth-keys` | profile (`512m`) |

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
  summary or `meta.json`, an interrupted repetition, or no recorded git commit.
  Excluded runs are listed with their reason on the raw-data page instead of
  being averaged in.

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
- Not a substitute for your own workload. The upstream is a deterministic fake,
  the prompts are fixed, and v0.1 measures non-streamed relay only.

## Layout

```
run.sh              the driver: check, build, up, run, suite, report,
                    compare, index, chart, publish
compose.yaml        postgres + fake-llm (+ k6), shared by every target
profiles/*.env      resource profiles: cores, CPU quota, memory per service
scenarios/          k6 scenarios and their shared helpers
fake-llm/           the deterministic fake upstream (OpenAI chat + Anthropic messages)
targets/<name>/     one gateway: compose service, config, target.sh, NOTES.md
tools/report.py     reports, medians over repetitions, A/B comparison
tools/charts.py     result index and SVG charts
tools/native_gen.py the native (oha) generator for high rates
tools/publish.py    run directories -> the website's dataset and raw tree
site/               the VitePress site published to GitHub Pages
METHODOLOGY.md      the rules a result must satisfy
```

## License

MIT, see [`LICENSE`](LICENSE).
