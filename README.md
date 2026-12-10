# StarMaster on Datastar and Remix 3: matched server benchmarks

The same e-commerce demo (StarMaster) built with Datastar and with Remix 3, measured under load with
the **page cache, runtime and vCPU count matched**, five repetitions per configuration in shuffled
order. This repository extends [delaneyj/open-letter-web-devs](https://github.com/delaneyj/open-letter-web-devs)
at commit [`4abe7a4`](https://github.com/delaneyj/open-letter-web-devs/tree/4abe7a46f26142862f0ea26f7651cdd18bd28687)
(the letter, its three stores and its scripts; original README in [`UPSTREAM-README.md`](UPSTREAM-README.md)).
The Remix store is not copied: Nix fetches [remix-run/remix@`642b1b0`](https://github.com/remix-run/remix/tree/642b1b0abb0c2c22c21ede4a5bb6bdc846be8cb8/demos/starmaster), the commit the letter measures.

## Status

| Phase | State | Data |
| --- | --- | --- |
| Server matrix: 24 configurations × 5 repetitions = 120 runs | **complete**, 120/120 ok, none excluded | [`matrix/`](results/timing-20261209/matrix/) |
| Core Web Vitals in a browser under load, stores as shipped | **complete**: 14 configurations × 4 load levels; 47 levels measured, 8 ended early, 1 not run | [`cwv/`](results/timing-20261209/cwv/) |
| Full ramp, the letter's 18 load levels, 1 repetition | **22 of 24** configurations; `2vcpu/remix-w2` cut by the run's time limit, `2vcpu/remix-bun-w2` not started | [`fullramp/`](results/timing-20261209/fullramp/) |

The full report, every number below included, is [`results/timing-20261209/report.md`](results/timing-20261209/report.md).
The headline comparison is the server matrix; the browser and full-ramp phases add context, not a
matched comparison (see their sections).

## The apps

| Name in the data | App | Runtime |
| --- | --- | --- |
| `tuned` | Datastar (`datastar-js/`, StarMaster sending the Remix demo's HTML and CSS) | Bun 1.4.4 |
| `tuned-node` | Datastar, the same source tree | Node 24.22.3 |
| `remix` | Remix 3 StarMaster demo at `642b1b0` | Node 24.22.3 |
| `remix-bun` | Remix 3 StarMaster demo at `642b1b0` | Bun 1.4.4 |
| `go` | Datastar on Go (`data-faster-go/`), no Remix counterpart on its runtime | Go |

**Page cache** is one switch for every app: `PAGE_CACHE=1` serves rendered catalog pages from a
cache, `PAGE_CACHE=0` renders every request. As shipped, the Datastar apps cache and Remix does not;
Remix gets an opt-in cache here (`nix/remix-page-cache.patch`). Each cache serves only anonymous
catalog requests; oha sends no cookies, so with the cache on every measured request can hit.
**vCPUs:** the app container is pinned to vCPU 0 (1 vCPU) or vCPUs 0 and 2 (2 vCPUs), one process.

## Datastar against Remix at 256 connections

Same runtime, same page cache, same vCPUs, all at 256 concurrent connections (oha, 15 s per level,
five URLs of the catalog). Median of 5 repetitions (min–max). Ratio = Datastar / Remix, paired by
repetition. rps ratio above 1: Datastar served more; p99 ratio below 1: Datastar's p99 was lower.
† n = repetitions with > 2 % CPU steal (kept, marked).

<img src="docs/charts/rps-256-cache-off.svg" width="49%" alt="Bar chart: successful requests per second at 256 connections, one app process, rendered-page cache off. Bun, 1 vCPU: Datastar 762, Remix 497; Bun, 2 vCPUs: Datastar 762, Remix 1,000; Node, 1 vCPU: Datastar 274, Remix 216; Node, 2 vCPUs: Datastar 597, Remix 456; Go, 1 vCPU: Datastar 857; Go, 2 vCPUs: Datastar 1,736."> <img src="docs/charts/rps-256-cache-on.svg" width="49%" alt="Bar chart: successful requests per second at 256 connections, one app process, rendered-page cache on. Bun, 1 vCPU: Datastar 9,721, Remix 10,635; Bun, 2 vCPUs: Datastar 11,182, Remix 10,690; Node, 1 vCPU: Datastar 4,354, Remix 4,831; Node, 2 vCPUs: Datastar 4,549, Remix 6,098; Go on its own scale: Datastar 32,434 on 1 vCPU, 63,484 on 2 vCPUs.">

| Runtime | vCPUs | Cache | Datastar rps | Remix rps | rps ratio | Datastar p99 ms | Remix p99 ms | p99 ratio |
|---|---|---|---|---|---|---|---|---|
| Bun | 1 | off | 762 (680–778) †1 | 497 (487–511) | 1.54 (1.33–1.57) †1 | 375.5 (366.5–455.1) †1 | 874.7 (848.7–906.5) | 0.42 (0.41–0.54) †1 |
| Bun | 1 | on | 9,721 (8,993–9,948) †1 | 10,635 (10,102–11,171) †1 | 0.93 (0.81–0.97) †2 | 159.1 (95.9–206.6) †1 | 69.2 (64.4–77.2) †1 | 2.30 (1.24–3.01) †2 |
| Bun | 2 | off | 762 (749–789) | 1,000 (909–1,025) †2 | 0.76 (0.73–0.87) †2 | 380.6 (362.6–416.2) | 488.5 (457.6–517.5) †2 | 0.81 (0.70–0.85) †2 |
| Bun | 2 | on | 11,182 (10,589–11,597) †1 | 10,690 (10,316–10,798) | 1.07 (0.99–1.08) †1 | 54.5 (49.8–59.4) †1 | 68.9 (62.4–75.0) | 0.77 (0.74–0.87) †1 |
| Node | 1 | off | 274 (252–280) †1 | 216 (199–226) †1 | 1.27 (1.21–1.32) †2 | 7,430.4 (7,390.7–8,212.1) †1 | 10,259.8 (10,169.5–10,404.8) †1 | 0.73 (0.71–0.80) †2 |
| Node | 1 | on | 4,354 (4,185–4,588) †2 | 4,831 (4,398–4,985) | 0.92 (0.86–0.99) †2 | 87.0 (62.2–237.1) †2 | 321.2 (304.9–374.0) | 0.28 (0.20–0.63) †2 |
| Node | 2 | off | 597 (549–607) †1 | 456 (312–490) †2 | 1.29 (1.24–1.76) †2 | 5,753.3 (5,633.5–6,290.9) †1 | 5,125.8 (4,000.5–9,185.1) †2 | 1.12 (0.68–1.41) †2 |
| Node | 2 | on | 4,549 (4,464–4,643) | 6,098 (5,263–8,030) | 0.76 (0.58–0.86) | 66.5 (59.8–76.3) | 132.8 (39.7–174.0) | 0.46 (0.44–1.58) |

What it says, and no more:

- **Rendering every request (cache off), one vCPU:** Datastar served 1.54× Remix's requests on Bun
  and 1.27× on Node, with a lower p99 on both.
- **Cache on, one vCPU:** Remix served slightly more (Datastar / Remix 0.93 on Bun, 0.92 on Node);
  p99 was higher for Datastar on Bun (2.30×) and lower on Node (0.28×).
- **Two vCPUs are not used alike.** Every app runs as one process. At 256 connections Datastar on
  Bun keeps one vCPU busy with cache off (0.97 / 0.05 busy) and so stays at 762 rps on both tiers,
  while Remix on Bun and on Node with cache off use both vCPUs (≈ 0.9 / 0.9). Datastar on Node with
  cache off also uses both (≈ 0.8 / 0.8). Read the 2-vCPU rows as "one process given two vCPUs",
  not as each framework's best use of two vCPUs; the two-worker runs below are that.
- **Errors:** 0.00 % in every cell at 256 connections.

### Every app at 256 connections

Requests per second, median (min–max); `go` is Datastar on Go.

| app | 1 vCPU cache off | 1 vCPU cache on | 2 vCPUs cache off | 2 vCPUs cache on |
|---|---|---|---|---|
| go | 857 (830–904) †2 | 32,434 (27,099–33,278) | 1,736 (1,717–1,794) †1 | 63,484 (53,501–65,239) |
| tuned | 762 (680–778) †1 | 9,721 (8,993–9,948) †1 | 762 (749–789) | 11,182 (10,589–11,597) †1 |
| tuned-node | 274 (252–280) †1 | 4,354 (4,185–4,588) †2 | 597 (549–607) †1 | 4,549 (4,464–4,643) |
| remix | 216 (199–226) †1 | 4,831 (4,398–4,985) | 456 (312–490) †2 | 6,098 (5,263–8,030) |
| remix-bun | 497 (487–511) | 10,635 (10,102–11,171) †1 | 1,000 (909–1,025) †2 | 10,690 (10,316–10,798) |

Two workers on 2 vCPUs, each app as shipped (Datastar with its cache on, Remix without), at 256
connections: `tuned` 21,696, `tuned-node` 8,943, `remix` 462, `remix-bun` 999 rps. These differ in
page cache, so they are not a matched comparison. p99 latency, errors, memory, peaks and every
paired effect (runtime, cache, 1 → 2 vCPUs, workers) are in the full
[report](results/timing-20261209/report.md).

## In a browser under load (stores as shipped)

The Remix team's `bench.ts` (unchanged, Chrome, 5 runs per level) measured each store alone while oha
held 0, 64, 256 or 1,024 connections on the same store. These runs use each store **as shipped**:
Datastar and Go with their page cache on, Remix without one. So unlike the matrix above, a
Datastar/Remix difference here includes the cache. Desktop LCP in ms, cold cache, median over the
five routes:

| config | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| 1vcpu/go | 122 | 126 | 130 | 144 |
| 1vcpu/tuned | 146 | 158 | 158 | 296 |
| 1vcpu/tuned-node | 148 | 158 | 462 | stopped by hand after 38.5 min |
| 1vcpu/remix | 160 | 338 | stopped by watchdog (12 min) | not run |
| 1vcpu/remix-bun | 156 | 238 | 856 | stopped by watchdog (12 min) |
| 2vcpu/go | 122 | 172 | 152 | 166 |
| 2vcpu/tuned | 150 | 156 | 178 | 262 |
| 2vcpu/tuned-node | 154 | 166 | 356 | stopped by watchdog (12 min) |
| 2vcpu/remix | 158 | 264 | 798 | failed: 30 s page timeout |
| 2vcpu/remix-bun | 174 | 186 | 430 | stopped by watchdog (12 min) |
| 2vcpu/tuned-w2 | 144 | 156 | 162 | 194 |
| 2vcpu/tuned-node-w2 | 150 | 152 | 198 | 608 |
| 2vcpu/remix-w2 | 172 | 260 | 862 | failed: 30 s page timeout |
| 2vcpu/remix-bun-w2 | 162 | 186 | 420 | stopped by watchdog (12 min) |

How a level ended is kept apart: **stopped by watchdog**, `bench.ts` had not finished after 12
minutes and was ended; **stopped by hand**, the first such level, ended after 38.5 minutes, before the
watchdog existed; **failed**, `bench.ts`'s own error; **not run**, levels after one that did not
complete, as in the letter. TTFB, mobile LCP, TBT, INP and CLS per level are in section 4 of the
[report](results/timing-20261209/report.md); `cwv/stopped-by-watchdog.tsv` lists every ended level
with its minutes.

## Full ramp (one repetition)

The letter's 18 levels, 1 to 2,048 connections, once per configuration: all 20 primary
configurations plus the two-worker Datastar runs (section 5 of the
[report](results/timing-20261209/report.md)). The Go and Bun apps and the two-worker runs recorded no
errors at any level; the single-process Node apps (Datastar on Node, Remix on Node) recorded client
timeouts and connection errors from 1,024 connections up (up to 18.9 % for Datastar on Node, cache off, 1 vCPU, at 1,792). With one
repetition these curves show shape, not differences between apps.

## Validity

- **Completeness:** 120 of 120 runs finished ok; every configuration has 5 repetitions, none left out.
- **Identity check per run:** a fresh container and database per repetition; the run fails unless
  the expected runtime and process count are found, pinned to the intended vCPUs, with the intended
  `PAGE_CACHE`, image ID and open-file limit (`identity.json`, all 120 `ok`).
- **Content gate before timing:** each of the five measured URLs must answer 200 with its catalog
  content (`bench/preflight.sh`). Before the matrix, `bench/pairs.sh` checked that the paired apps
  serve the same pages on the full catalog (`bench/equiv.mjs`) and that each page cache really
  serves (or bypasses) the catalog pages (`bench/cache-check.mjs`); all passed.
- **Capped levels** (load generator saturated, oha failure, store changed mid-run) would be left out:
  there are none. **Noisy levels** (> 2 % CPU steal on the app or load-generator vCPUs) are kept
  and marked †: 140 of 720 levels (19 %), steal up to 11.7 % on some levels.
- **Shuffled order:** each repetition runs all 24 configurations in its own seeded random order
  (`order.json`); ratios pair repetition n of one app with repetition n of the other.
- **One machine:** an 8-vCPU KVM VM (AMD EPYC 9554P, 16 GB, Ubuntu 24.04, Docker 29.1.3); app on
  vCPU 0 or 0,2, oha 1.17.0 on vCPUs 4–7, harness on 1 and 3. `bench/vcpu-probe.sh` measured the
  2-vCPU tier at 1.8–2.2× one vCPU before and after every repetition. vCPUs are virtual: nothing
  here says which physical cores or SMT threads they were.
- **Not shown:** an earlier attempt was aborted after 60 runs because oha's default open-file limit
  (1024) produced client-side errors at 1,024+ connections. The harness was fixed (`--ulimit
  nofile=65536`) and the matrix was rerun from scratch; only the rerun is published. Pilot runs and
  the partial full ramp of `2vcpu/remix-w2` are not published either.
- **Same harness throughout:** the matrix, browser and full-ramp phases ran the same code, recorded
  as `harness_rev` in `matrix/meta.json`.

## Reproduce

Everything builds with [Nix](https://nixos.org) (flakes enabled). On a Linux machine with Docker
and at least 8 vCPUs:

```sh
nix build .#image && docker load < result          # one image, all stores (STORE selects one)
# seed the template volume once per store, then the full-catalog gates (bench/README.md, "Order of a full run")
MODE=local bench/pairs.sh
# the matrix as run here: 5 repetitions, seed 20261209, app on vCPU 0 or 0,2, oha on 4-7, harness on 1,3
taskset -c 1,3 env MODE=local LOAD_CPUS=4-7 REPS=5 SEED=20261209 APP_CPUS_1=0 APP_CPUS_2=0,2 \
  OUT=results/timing-<date>/matrix bench/matrix.sh
# browser, per store and tier (as shipped): e.g. Go on 1 vCPU; WORKERS=2 for the two-worker runs
taskset -c 1,3 env MODE=local LOAD_CPUS=4-7 STORE=go WORKERS=1 APP_CPUS=0 CWV_CPUS=1,3 CWV_DIR=$PWD \
  OUT=results/timing-<date> bench/cwv.sh
# full ramp, per store, page cache and tier: the letter's 18 levels, one repetition
taskset -c 1,3 env MODE=local LOAD_CPUS=4-7 STORE=go PAGE_CACHE=1 APP_CPUS=0 REP=1 \
  LOADS="1 4 8 16 32 64 128 256 384 512 640 768 896 1024 1280 1536 1792 2048" \
  OUT=results/timing-<date>/fullramp bench/ramp.sh
python3 bench/report.py results/timing-<date>
```

`bench/README.md` documents every script, flag and field. To regenerate the report from the
published data: `python3 bench/report.py results/timing-20261209 --out /tmp/report.md`.

## The published data

`results/timing-20261209/` keeps the harness's layout: `matrix/` and `fullramp/` with
`<tier>/<variant>/r<rep>/{server,oha}-c<conns>.json` and `identity.json` (the matrix also
`runs.jsonl`, `order.json`, `meta.json` and `vcpu-probe/`), and `cwv/<tier>/<variant>/` with
`bench.ts`'s report per level (`cwv-c<conns>.md`), `levels.jsonl`, the oha results under load and
`identity.json`. It is an allowlisted projection made by `bench/export.py`: the fields `report.py`
and a reader need (throughput, latency percentiles, errors, CPU and steal per vCPU, memory, process
roles, flags, image digests, machine model, run order, the browser tables and each failed level's
first error line). Store logs, raw CPU probes, process IDs and command lines, container IDs, host
names, kernel strings and browser stack traces are left out. `report.py` gives the same report on
the projection as on the raw run. The harness revision is recorded in `matrix/meta.json`
(`harness_rev`); it is the code in this repository apart from `bench/report.py` (formats results),
`bench/export.py` and `bench/charts-256.py` (draws `docs/charts/` from the matrix and checks its
numbers: `python3 bench/charts-256.py docs/charts results/timing-20261209`).

Earlier result folders (`results/*-20261207`) are the letter's own, from upstream, unchanged.

## License

MIT (`LICENSE`). See `NOTICE` for the work of others in this repository.
