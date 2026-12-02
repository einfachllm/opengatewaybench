# Open Gateway Bench

A reproducible load-test harness for AI gateways, and the results it produces.

Every target is a published image pinned by digest, every run records the
commit, the image digest, the host and the resource limits Docker actually
applied, and every report is generated from raw k6 output that is stored next
to it. The rules that keep a comparison honest are in
[`METHODOLOGY.md`](METHODOLOGY.md).

**Status: v0.1.** One scenario (`01-chat-nonstream`, a constant arrival rate of
200 req/s on the `small` profile) and two targets (`einfachllm`, `litellm`).
More scenarios and targets are added around that core; anything not listed in
the target table below is simply not measured yet, which is different from
being slow.

## Quick start

Requirements: Docker Engine with the compose v2 plugin, `bash`, `curl`,
`python3` (3.8+). k6 runs as a container; nothing is installed on the host.

```bash
git clone https://github.com/einfachllm/opengatewaybench
cd opengatewaybench

./run.sh check  -p small -t einfachllm    # host, cores, limits
./run.sh build  -t einfachllm             # pull the image, build the fake
./run.sh run 01 -p small -t einfachllm --repeat 3
./run.sh run 01 -p small -t litellm    --repeat 3
```

Each run leaves `results/small/<target>/<UTC time>_01-chat-nonstream_<target>_small/`
with `report.md`, `figures.json`, and one directory per repetition holding the
raw k6 summary, `meta.json`, container stats and the gateway log. Use
`./run.sh compare A B` for a baseline/candidate diff.

## Targets

| target | image | key |
|---|---|---|
| `einfachllm` | `ghcr.io/einfachllm/einfachllm@sha256:e09480c3…` (v0.3.0) | `POST /admin/keys` |
| `litellm` | `litellm/litellm@sha256:ce00096d…` (v1.111.0) | `POST /key/generate` |

A target is a directory under `targets/`: a `compose.yaml` that defines the
service `gateway` on port 8000, and a `target.sh` with the hooks the driver
needs (`TARGET_HEALTH_PATH`, `target_build`, `target_mint_key`,
`target_version`, optional `target_pre_up`). See
[`METHODOLOGY.md`](METHODOLOGY.md#adding-a-target).

## What this is not

- Not a vendor scoreboard. A result describes one published image under one
  profile on one machine; the raw artifacts are there so a different setup can
  be measured.
- Not a feature comparison. Each target runs the controls its own build
  supports; a control a target does not have is recorded as *not available*,
  never as zero.
- Not a substitute for your own workload. The upstream is a deterministic fake,
  the prompts are fixed, and v0.1 measures non-streamed relay only.

## Layout

```
run.sh              the driver: check, build, up, run, suite, report, compare
compose.yaml        postgres + fake-llm (+ k6), shared by every target
profiles/*.env      resource profiles: cores, CPU quota, memory per service
scenarios/          k6 scenarios and their shared helpers
fake-llm/           the deterministic OpenAI-compatible upstream
targets/<name>/     one gateway: compose service, config, target.sh hooks
tools/report.py     reports, medians over repetitions, A/B comparison
methodology         the rules a result must satisfy
```

## License

MIT, see [`LICENSE`](LICENSE).
