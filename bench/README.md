# Server matrix: every store at 1 and 2 vCPUs, page cache on and off, repeated

`vm-ramp.sh` is the letter's ramp, kept as it was. The scripts below generalize it: any set of app
vCPUs and load-generator vCPUs, a fresh container and database per repetition, an identity check,
a warmup, repetitions in shuffled order, and enough CPU and machine data to judge each number.

| Script | What it does |
| --- | --- |
| `ramp.sh` | One store, one tier, one page-cache mode (`PAGE_CACHE`), one repetition: start, identity check, warmup, oha at each level of `LOADS` |
| `matrix.sh` | `REPS` repetitions of the 20 primary configurations and the extras, shuffled per repetition, vCPU probe before and after each |
| `vcpu-probe.sh` | Usable capacity of the allocated vCPUs: a CPU-bound loop on one app vCPU, then on all of them |
| `meta.sh` | `meta.json`: CPUs, kernel, Docker, image tag and ID, helper digests, runtime versions, commit, date |
| `summary.py` | `summary.csv` and `summary.md`: median and min–max over repetitions, every flag |
| `report.py` | `report.md` of a timed run (matrix, cwv, fullramp): Datastar against Remix at 256 connections first, then validity (capped: loadgen_saturated, oha_failed or store_changed; noisy: steal), per-configuration numbers, ratios paired by repetition (runtime, cache, 1 → 2 vCPUs, two workers), browser and full ramp, no ranking; apps named in plain words (Datastar on Bun, ...), store names only in its data key; `report_test.py` checks it on a synthetic tree |
| `export.py` | Public copy of a timed run: an allowlisted projection of every result file in the same layout (`report.py` gives the same report on it), then a scan for host names, addresses, paths and credentials |
| `cwv.sh` | One store, one tier: Core Web Vitals with bench.ts at each level of `CWV_LOADS`, idle and under oha load |
| `cwv_summary.py` | `summary-cwv.csv` and `summary-cwv.md`: bench.ts's tables per tier × variant × level |
| `preflight.sh` | Content gate before timing: each measured URL answers 200 with the catalog content in `routes-expect.tsv` |
| `equiv.mjs` | Pair check: two stores serve the same pages, headers and client files, with only per-request randomness masked (nonces, cookie values, Remix's hydration ids, the ETag of a body that held one of them) and, on `/analytics`, only the live metric fields (KPI values, latency cells, each chart's latest value and points, the hubs signal, the viewer list, the same metrics by key in Remix's rmx-data, and Go's own forms of them; layout numbers and text stay compared); `--allow=<pair>` accepts only `equiv-exceptions.json` |
| `cache-check.mjs` | Cache gate: does a store serve its catalog pages from its page cache (`on`) or render every request (`off`), and does the cache keep visitors apart (encodings, cookies, a guest with a cart, a signed-in user)? |
| `fixture.sh` | Small catalog for local correctness checks (never timing): the first N products plus those the measured URLs need |
| `pairs.sh` | Full-catalog gate before timing: every pair of variants started from the template, content gate on each, `equiv.mjs` between them; then the cache gate, `cache-check.mjs` on every primary store in both modes |

**Order of a full run on the VM** (each step must pass before the next):

1. `meta.sh` and `vcpu-probe.sh`: record the machine and the usable capacity of the app vCPUs.
2. Build the image on the VM (`nix build .#image`; the first build reports the real `outputHash`
   for `nix/starmaster-tuned.nix`, which replaces `lib.fakeHash` in a commit), `docker load` it,
   seed the template volume `olwd-data` one store at a time.
3. `pairs.sh`: content gate and equivalence on the full catalog for every pair, then the cache gate.
   Stop on any failure.
4. `matrix.sh` (`REPS=5`), then `cwv.sh` for each tier and variant, then `summary.py` and
   `cwv_summary.py`.

**Content gate.** Equal answers are not enough (two stores can agree on a 404 or an empty listing).
Before anything is timed, `ramp.sh` and `cwv.sh` run `preflight.sh` inside the helper; the run fails
(exit 3, `identity.json` lists the problem) unless every one of the five URLs answers 200 and contains
its catalog content: the home page's 500+ category links, the collection's category link, the
category's subcategory link, all 24 product links of `3d-anatomy-models`, and the product's heading.

**Machine.** Every step runs as `bash -s` with Docker, either here (`MODE=local`) or on the test VM
over ssh (`MODE=ssh VM=<ssh host>`, `DOCKER='sudo docker'` if the user is not in the docker group).
Reads of `/proc/stat`, the cgroup v2 tree and `/proc/<pid>` go through a privileged alpine helper
container pinned to `LOAD_CPUS`, so they see the same machine on a VM and on Docker Desktop. The
store runs with `--network=host` by default (`STORE_NET=publish` uses `-p 8080:8080` as the
letter's README, `UPSTREAM-README.md`, does; loopback traffic then passes through docker-proxy).

**Before a run.** Load the image (`docker load < result` from `nix build .#image`) and seed a
template volume once, e.g. by running the image with `-v olwd-data:/data` for each store until it
answers, then stopping it. Every repetition copies that volume into a fresh `olwd-run` volume.
`IMAGE` (default `starmaster:latest`) is resolved once to its immutable image ID on the machine
(`matrix.sh` once for all runs and passes it on as `IMAGE_ID`; `ramp.sh`, `cwv.sh` and `pairs.sh`
when run alone), and every store container runs that ID with `--pull=never`: an image that is not
loaded fails the run, the app image is never pulled (only the oha and helper images, pinned by
digest, are). `meta.json` and `identity.json` record the tag and the ID; the identity check fails
when the container runs another image.

    REPS=5 LOAD_CPUS=2-7 MODE=ssh VM=bench-vm DOCKER='sudo docker' bench/matrix.sh
    python3 bench/summary.py results/matrix-<date> results/vm-20261207

`DRY_RUN=1` (ramp.sh, matrix.sh, cwv.sh, pairs.sh, vcpu-probe.sh) prints every command instead of
running it.

**Configurations.** Primary, 20: go, tuned, tuned-node, remix and remix-bun × page cache on and off
× `1vcpu` (the store on `APP_CPUS_1`, default `0`) and `2vcpu` (`APP_CPUS_2`, default `0,1`), one
worker each, with `PAGE_CACHE=1` or `0` passed explicitly (variants `<store>-cache-on` and
`<store>-cache-off`). Extras, labelled apart and run as shipped (`PAGE_CACHE` unset): tuned,
tuned-node, remix and remix-bun with `WORKERS=2` at `2vcpu` (variants `<store>-w2`), and with
`INCLUDE_NATIVE=1` remix-bun-native at both tiers. Go gets `GOMAXPROCS` = the number of app vCPUs.
`matrix.sh` computes every configuration's output directory with `ramp.sh` itself and refuses to
start when two share one (e.g. `APP_CPUS_1` and `APP_CPUS_2` both two vCPUs). `order.json` lists
the configurations (id `<tier>/<variant>`, kind primary or extra, `page_cache`, `cache`,
`as_shipped`) and each repetition's order of ids; `runs.jsonl` carries the same fields per run.

**Page cache.** One knob for every store: `PAGE_CACHE=1` (on) or `0` (off); unset = as shipped.
As shipped, Datastar (tuned, tuned-node) and Go cache rendered catalog pages and Remix renders every
request; with `PAGE_CACHE=1`, remix and remix-bun run `remix-starmaster-cached` (the demo with
`nix/remix-page-cache.patch`). Off means every request renders its page (no page cache, no request
coalescing); SQLite and the OS keep their own caches. A cache hits only for anonymous catalog
requests (Remix: only without a Cookie header), never replays cookies or a personalized page, keys
by path (and query where the page reads it) and content encoding. Datastar and Remix entries expire
after `PAGE_CACHE_TTL_MS`; Go's as-shipped cache has no TTL (a bounded LRU of 96 entries), which
relies on the seeded catalog never changing while the store runs. `as_shipped`
is true when a run's cache is the store's default: go, tuned and tuned-node `-cache-on`, remix and
remix-bun `-cache-off`, and every extra.

**Workers.** `WORKERS=2` makes the image start the store through `nix/cluster.mjs`: a primary
process of the same runtime forks two workers with `node:cluster`, each running the store's usual
entry with its usual flags (one after the other: the second starts once the first accepts
connections, because both open the SQLite database in WAL mode at startup and a simultaneous open
fails with "database is locked"). Node's primary accepts every connection and hands them to the
workers in turn (round-robin, Node's default); Bun's workers each listen with `SO_REUSEPORT` and
the kernel spreads the connections by hash. With `WORKERS=1` the store runs as one process exactly
as before. Everything a store keeps in memory is per worker: the Datastar page cache, live
analytics (request counts, presence) and its WAL checkpoint thread, Remix's in-process caches. The
database (and Remix's file sessions) is shared. `procs_cpu` shows how the load split.

**Identity.** After the store answers 200 on `/` and on the five load routes, `ramp.sh` lists
every process in the store's cgroup (command line, executable, working directory, threads,
`Cpus_allowed_list`) and fails the run (exit 3) unless the container runs the resolved image ID,
STORE, WORKERS (or GOMAXPROCS) and the cpuset match, every process is restricted to `APP_CPUS`,
and the content gate below passes. `PAGE_CACHE` in the container must be what the run passed (or
absent when unset), no other `PAGE_CACHE_*` variable may be set (timed runs never carry the probe
header), and remix and remix-bun must run from the cached Remix package (a working directory under
`/nix/store/<hash>-remix-starmaster-cached-0-unstable/`) exactly when `PAGE_CACHE=1`.
`identity.json` records `page_cache`, `cache` and `as_shipped`. Each process is either an application process (the store's
runtime: node, bun, or Go's `data-faster-go`, which `wrapProgram` runs as `.data-faster-go-wrapped`)
or an allowed helper, a child of an application process (only tuned-node's esbuild service, which
tsx starts; recorded under `helpers` in `identity.json`); anything else fails. Only application
processes count: 1 for one worker, 3 for `WORKERS=2` (the launcher's primary and two workers;
`EXPECT_PROCS` overrides it), with exactly one of them not a child of another. The environment
is what the harness itself passed, so every application process must also run the store's entry:
go `-listen` and `-db /data/data-faster.db`; tuned `src/index.ts` and tuned-node
`src/node/server.ts` in `.../share/starmaster-tuned`; remix and remix-bun `server.ts` (never
`server-bun-native.ts`) and remix-bun-native `server-bun-native.ts` in `.../demos/starmaster`.
With `WORKERS=2` the primary runs `cluster.mjs <entry>` and each worker the runtime with the
entry resolved against its directory (`node:cluster` in Node and Bun alike); with one worker no
process runs `cluster.mjs`.

**Output.** `$OUT/<tier>/<variant>/r<rep>/server-c<conns>.json` keeps the letter's fields (`conns`,
`seconds`, `rps`, `error_pct`, `p50_ms`, `p95_ms`, `p99_ms`, `cpu_cores`, `store_cgroup_cores`,
`rss_peak_mb`, computed the same way; `cpu_cores` is summed over the app vCPUs) and adds:

| Field | Meaning |
| --- | --- |
| `app_vcpus`, `app_busy_cores`, `app_busy_per_vcpu` | busy share (user+nice+system+irq+softirq) of each app vCPU, and the sum |
| `app_steal_pct`, `load_steal_pct` | steal time on the app and load vCPUs |
| `load_busy_cores`, `load_busy_pct` | the same busy share over `LOAD_CPUS` |
| `load_cgroup_cores` | CPU time of the oha container itself |
| `store_procs`, `store_threads` | peak processes and threads in the store's cgroup |
| `procs_cpu` | each process in the store's cgroup at the end of the level: `pid`, `ppid`, `role` (`main` for a single process, `primary` and `worker` with `WORKERS=2`, `helper` for tuned-node's esbuild) and `cpu_s`, its CPU seconds (utime+stime) during the level |
| `flags` | `loadgen_saturated` (load vCPUs > 75 % busy), `steal` (> 2 %), `store_changed` (restart, OOM, new pid), `procs_changed`, `oha_failed` |
| `page_cache`, `cache`, `as_shipped` | `PAGE_CACHE` as passed (`"1"`, `"0"` or null for unset), the page cache the run had (`on`, `off`), and whether that is the store as shipped |

Next to it: `oha-c<conns>.json` (oha's report), `probe-c<conns>.json` (raw CPU and memory
deltas), `identity.json`, `setup.tsv` (copied files, route statuses) and `store.log`. The matrix
adds `order.json` (seed and order per repetition), `runs.jsonl` (every run, failed ones included),
`vcpu-probe/r<rep>-{before,after}.json` and `meta.json`.

**vCPU probe.** The ratio is the usable capacity of the 2 allocated vCPUs relative to one of them.
It says nothing about physical cores or SMT placement. With `BUSY_LOAD=1` the loop that keeps
`LOAD_CPUS` busy runs only as long as the busy phase needs (its runs times `PROBE_SECONDS` + 10 s)
and removes itself; the machine side also removes the probe's containers on any exit (EXIT, HUP,
INT, TERM).

**Cache gate.** `pairs.sh` ends with `cache-check.mjs` on every primary store in both modes, each
on a fresh container of its own started with `PAGE_CACHE_PROBE=1` and never used for timing:

    node bench/cache-check.mjs <base-url> <store> <on|off> [--reps=3] [--json out.json]

It needs no timing-path instrumentation. Two anonymous clients without cookies (as oha) and
with a connection each request the five measured URLs in turns with `Accept-Encoding` `br, gzip`,
`gzip` and none. Hit or render is read from the per-render randomness of the body (Datastar's
nonce, Remix's nonce and hydration ids: the same values again = a replayed render) and, for Go
(no randomness), from `X-Page-Cache: hit|render`, which the stores add only with
`PAGE_CACHE_PROBE=1` (Remix's cache adds it too; it must then agree with the body). `on`: after the
first response of each URL and encoding, hits only; `off`: no two responses share a render. Also:
Content-Encoding is one the request accepted and the body decodes (Go answers a gzip-only request
uncompressed), responses with different encodings never carry the same bytes, no cookie value is
ever set to two clients, and a request that sends cookies never gets another client's. Then a
guest puts the product of the fifth URL in its cart twice and a new user signs up (Datastar
`/api/cart/add`, `/auth/signup`; Remix the same paths; Go `/cart/add/<slug>`, `/account/register`,
which allows one sign-up per address per 15 minutes, hence a fresh store): their pages must be
rendered for them (never a hit, no randomness of another response) and show the cart count or
the username; afterwards an anonymous client with a cookie jar and a new one without must see
neither, and with `on` the new one still gets the shared entry. It prints a PASS/FAIL table and
exits 1 on any failure.

**Pairs per mode.** `pairs.sh` compares each store with its page cache on (side A) and off (side
B), strictly except for one documented difference: the Datastar cache adds an ETag (`W/"hash-version"`,
on 200 and on 404 catalog pages) that its render path does not send (`datastar-cache-etag` and
`datastar-cache-etag-404` in `equiv-exceptions.json`, exact strings, side A on). The runtime pairs
(remix~remix-bun, tuned~tuned-node, with their exceptions) run in both modes; remix~remix-bun-native
and the two-worker pairs run as shipped.

**Linux-only gates.** Everything that starts a container (`ramp.sh`, `matrix.sh`, `cwv.sh`,
`pairs.sh` with its cache gate, `vcpu-probe.sh`) runs on the authorized Linux VM only; locally only
`DRY_RUN=1` with a `DOCKER` that never calls Docker, the summaries and their tests, and
`equiv.mjs` and `cache-check.mjs` against fixture servers started by hand.

**Check the summary against the letter.** `python3 bench/summary_test.py` runs
`bench/summary.py results/vm-20261207` and checks the letter's peaks: Go 32,395 rps at 256
connections, Remix 675 rps at 4, every row as shipped (tier `1vcpu-letter`). `summary.md` tabulates
the primary configurations, the extras and the letter's runs in separate sections, each row with
its cache and whether it is as shipped.

# Core Web Vitals under load

`cwv.sh` is the letter's browser method for one store and one tier: the Remix team's
`demos/starmaster/scripts/bench.ts` (remix-run/remix `642b1b0`, unchanged, median of `CWV_RUNS`
runs, default 5: desktop cold and warm, mobile with 4x CPU and Fast 4G, INP) with both of its sites
(`--datastar=` and `--remix=`) pointing at the same store. It starts the store and checks its
identity with `ramp.sh`'s machine library (same settings: `STORE`, `WORKERS`, `APP_CPUS`,
`LOAD_CPUS`, `MODE`, `VM`, `DOCKER`, `OUT`, `DRY_RUN`, ...), then for each level of `CWV_LOADS`
(default `0 64 256 1024`; 0 = idle):

1. starts oha pinned to `LOAD_CPUS` with the letter's flags and URL list at that many connections
   (for `CWV_LOAD_SECONDS`, default 3600, as a cap) and waits `CWV_SETTLE` seconds (default 5),
2. runs bench.ts on the machine pinned to `CWV_CPUS`: `cd $CWV_DIR && $CWV_CMD --datastar=<store>
   --remix=<store> --runs=$CWV_RUNS $CWV_ARGS`, by default
   `CWV_CMD="taskset -c $CWV_CPUS nix run .#cwv --"`,
3. stops oha with SIGINT (it prints its report then) and keeps the report.

When bench.ts does not print its report at a level (a page that does not load within
Playwright's 30 s ends it with `page.goto: Timeout 30000ms exceeded` and exit 1, as
`results/cwv-load-20261207/cwv-remix-c512.md`), the higher levels are not run for that store.
`CWV_ARGS` passes bench.ts flags such as `--skip-inp`; `--json` is refused because it replaces the
Markdown report.

    STORE=go APP_CPUS=0 CWV_CPUS=2-3 LOAD_CPUS=4-7 MODE=ssh VM=bench-vm DOCKER='sudo docker' \
      CWV_DIR=dstarcomparison bench/cwv.sh
    STORE=tuned WORKERS=2 APP_CPUS=0,1 CWV_CPUS=2-3 LOAD_CPUS=4-7 MODE=ssh VM=bench-vm \
      DOCKER='sudo docker' CWV_DIR=dstarcomparison bench/cwv.sh
    python3 bench/cwv_summary.py results/matrix-<date> results/cwv-load-20261207

The tiers and variants are the server matrix's stores as shipped (go, tuned, tuned-node, remix,
remix-bun, optionally remix-bun-native, at `APP_CPUS=0` and `APP_CPUS=0,1`, the JavaScript stores
also with `WORKERS=2` at 2 vCPUs); run `cwv.sh` once for each. Browser runs never set the page
cache: `cwv.sh` refuses `PAGE_CACHE`, and `identity.json` and `levels.jsonl` record `page_cache`
null, the store's default `cache` and `as_shipped` true. On the 8-vCPU VM: the store on 0 or 0-1, Chrome on 2-3, oha
on 4-7.

**VM setup for bench.ts.** Once, on the VM (Nix with flakes, the user able to run `taskset`):

    rsync -a --exclude results ./ bench-vm:dstarcomparison/     # from this checkout
    ssh bench-vm 'cd dstarcomparison && nix run .#fetch && nix run .#install'
    ssh bench-vm 'cd dstarcomparison && taskset -c 2-3 nix run .#cwv -- --help'

`fetch` clones the Remix demo at `642b1b0` and the catalog, `install` installs its dependencies;
the flake pins Playwright's Chromium to the version of the Remix lockfile (1.63.0), so nothing is
downloaded at run time. bench.ts needs no database of its own: it only drives the browser. The store
runs from the image and template volume as for `ramp.sh`. `CWV_DIR` is that checkout on the VM
(relative to the ssh user's home).

**Output.** `$OUT/cwv/<tier>/<variant>/cwv-c<level>.md` is bench.ts's stdout and stderr, as the
letter's `results/cwv-load-20261207` files. Next to it: `oha-c<level>.json` (oha's report),
`levels.jsonl` (one line per level: `status` ok, failed or not_run, bench.ts's exit and first error
line, oha's rate of 2xx responses, the store's state, and the flags `oha_failed`, `oha_ended_early`
(oha stopped before bench.ts finished) and `store_changed`, and `page_cache`, `cache`, `as_shipped`),
`identity.json`, `setup.tsv` and `store.log`.

**Summary.** `cwv_summary.py` reads `cwv.sh` output and the letter's flat reports
(`cwv-<store>-c<level>.md`, as the tier `1vcpu-letter`, as shipped) and writes `summary-cwv.csv`
(one row per value: cache, as_shipped, section, route, metric, the Datastar and the Remix 3 column) and `summary-cwv.md` (desktop
cold TTFB and LCP, warm LCP, mobile LCP and TBT, INP worst and median, CLS, per tier × variant ×
level). Both columns measure the same store, so they show how far two measurements of one store
lie apart. `python3 bench/cwv_summary_test.py` checks it against `results/cwv-load-20261207`.
