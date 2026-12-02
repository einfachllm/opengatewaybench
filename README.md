# Open Gateway Bench

A reproducible load-test harness for AI gateways, the results it produces, and
a website that publishes them: **https://einfachllm.github.io/opengatewaybench/**

Every target is a published image pinned by digest, every run records the
commit, the image digest, the host and the resource limits Docker actually
applied, and every report is generated from raw k6 output that is stored next
to it. The rules that keep a comparison honest are in
[`METHODOLOGY.md`](METHODOLOGY.md).

**Status: v0.2.** Three scenarios: `00-baseline-fake` (the harness floor,
run against the `baseline` target), `01-chat-nonstream` (constant 200 req/s),
and `03-ramp-capacity` (stepped arrival rate until the SLO breaks). Six
gateways are configured (`einfachllm`, `litellm`, `bifrost`, `kong`, `new-api`,
`portkey`). There is also one target-specific scenario,
`litellm-messages-nonstream`, which measures LiteLLM's Anthropic `/v1/messages`
route without putting non-comparable targets on that table. Anything not listed
in the target table below is simply not measured yet, which is different from
being slow.

## Quick start

Requirements: Docker Engine with the compose v2 plugin, `bash`, `curl`,
`python3` (3.8+). k6 runs as a container; nothing is installed on the host.

```bash
git clone https://github.com/einfachllm/opengatewaybench
cd opengatewaybench

./run.sh check  -p small -t einfachllm    # host, cores, limits
./run.sh build  -t einfachllm             # pull the image, build the fake
./run.sh run 00 -p small -t baseline   --repeat 3   # harness floor
./run.sh run 01 -p small -t einfachllm --repeat 3
./run.sh run 01 -p small -t litellm    --repeat 3
./run.sh run 03 -p small -t einfachllm --repeat 3   # capacity ramp
./run.sh run litellm-messages -p small -t litellm --repeat 3

./run.sh publish                          # regenerate the website's dataset
```

Each run leaves `results/small/<target>/<UTC time>_01-chat-nonstream_<target>_small/`
with `report.md`, `figures.json`, and one directory per repetition holding the
raw k6 summary, `meta.json`, container stats and the gateway log. Use
`./run.sh compare A B` for a baseline/candidate diff.

## Targets

| target | image | key | gateway budget |
|---|---|---|---|
| `einfachllm` | `ghcr.io/einfachllm/einfachllm@sha256:e09480c3…` (v0.3.0) | `POST /admin/keys` | profile (`512m`) |
| `litellm` | `litellm/litellm@sha256:7e26f198…` (v1.112.0) | `POST /key/generate` | `LITELLM_MEM` (`5g`) |
| `bifrost` | `maximhq/bifrost@sha256:5d36913f…` (v2.7.0 OSS) | static virtual key in `config.json` | `BIFROST_MEM` (`512m`) |
| `kong` | `kong@sha256:e9b87ddd0e60…` (3.9.5 OSS) | static HS256 JWT | `KONG_MEM` (`1g`) |
| `new-api` | `calciumion/new-api@sha256:3015ce453f9a…` (v1.0.0-rc.52) | Admin API seed | `NEWAPI_MEM` (`1g`) |
| `portkey` | `portkeyai/gateway@sha256:97f094d9…` (v1.15.2 OSS) | none (no inbound auth in OSS) | `PORTKEY_MEM` (`512m`) |

`baseline` is not a gateway and is not in that table: it exposes the local
`fake-llm` directly so scenario 00 can measure the harness floor. Because it is
built from this checkout, it is never published or ranked.

Every target carries its own memory default because a runtime that does not fit
the `small` profile's 512 MiB relay budget would be measured as an OOM kill
rather than as a gateway. `meta.json` records the limits Docker actually
applied, and the memory pre-check counts the target override, not the profile
value; read the applied values when comparing.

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
fake-llm/           the deterministic OpenAI-compatible upstream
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
