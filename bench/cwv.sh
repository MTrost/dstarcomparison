#!/usr/bin/env bash
# Core Web Vitals of one store at one vCPU tier, idle and under load: the letter's browser method
# (the Remix team's demos/starmaster/scripts/bench.ts, unchanged, median of CWV_RUNS runs) with
# both of its sites (--datastar= and --remix=) pointing at the same store. It
#   1. starts the store and checks its identity with bench/ramp.sh's machine library (fresh copy of
#      the template volume, --cpuset-cpus=APP_CPUS, identity.json, exit 3 on a mismatch),
#   2. for each level in CWV_LOADS (0 = idle): starts oha pinned to LOAD_CPUS with the letter's
#      flags and URL list at that many connections, waits CWV_SETTLE seconds, runs bench.ts on the
#      machine pinned to CWV_CPUS, then stops oha (SIGINT, so it prints its report) and keeps it,
#   3. stops at the first level where bench.ts does not print its report (a page that does not load
#      within Playwright's 30 s ends it with a TimeoutError and exit 1); higher levels are not run.
#
#   STORE=go APP_CPUS=0,1 CWV_CPUS=2-3 LOAD_CPUS=4-7 MODE=ssh VM=bench-vm DOCKER='sudo docker' \
#     CWV_DIR=dstarcomparison bench/cwv.sh
#   DRY_RUN=1 STORE=remix-bun APP_CPUS=0,1 CWV_CPUS=2-3 LOAD_CPUS=4-7 bench/cwv.sh   (prints the commands)
#
# bench.ts runs as "cd CWV_DIR && CWV_CMD --datastar=<store> --remix=<store> --runs=CWV_RUNS
# CWV_ARGS" on the machine. CWV_DIR is a checkout of this repository there (after nix run .#fetch
# and nix run .#install; bench/README.md); the default CWV_CMD is "taskset -c CWV_CPUS nix run
# .#cwv --". A CWV_CMD of your own does its own pinning.
#
# Output: $OUT/cwv/<tier>/<variant>/ with cwv-c<level>.md (bench.ts's stdout and stderr, as the
# letter's results/cwv-load-20261207), oha-c<level>.json (oha's report), levels.jsonl (one line per
# level: ok, failed or not_run, oha's rate, flags), identity.json, setup.tsv and store.log.
# Everything bench/ramp.sh reads for the store and the machine (WORKERS, APP_CPUS, LOAD_CPUS,
# MEMORY, IMAGE, IMAGE_ID, DATA_TEMPLATE, OHA_IMAGE, HELPER_IMAGE, STORE_NET, MODE, VM, DOCKER, OUT,
# DRY_RUN) applies here too. Browser runs measure the stores as shipped: PAGE_CACHE must be unset
# (the identity check then fails on a PAGE_CACHE in the container), and identity.json and every
# line of levels.jsonl record page_cache null, the cache the store ships with and as_shipped true.
set -euo pipefail

CWV_CPUS="${CWV_CPUS:?set CWV_CPUS to the vCPUs of the browser, e.g. 2-3}"
CWV_LOADS="${CWV_LOADS:-0 64 256 1024}"
CWV_RUNS="${CWV_RUNS:-5}"
CWV_ARGS="${CWV_ARGS:-}"
CWV_CMD="${CWV_CMD:-taskset -c $CWV_CPUS nix run .#cwv --}"
CWV_LOAD_SECONDS="${CWV_LOAD_SECONDS:-3600}"
CWV_SETTLE="${CWV_SETTLE:-5}"
STEP_EXTRA_VARS="CWV_DIR CWV_CMD CWV_RUNS CWV_ARGS CWV_LOAD_SECONDS CWV_SETTLE"
# The settings, the machine library, step and identity_json (sourcing runs nothing).
# shellcheck source=bench/ramp.sh
. "$(dirname "$0")/ramp.sh"

die() { echo "cwv: $*" >&2; exit 1; }
[ "$MODE" = local ] || [ -n "${CWV_DIR:-}" ] || die "MODE=ssh needs CWV_DIR, the repository checkout on $VM"
CWV_DIR="${CWV_DIR:-$PWD}"
CWV_SET=$(jq -cn --arg s "$CWV_CPUS" "$JQ_CPUS"' $s | cpus')
[ "$(jq -n "$CWV_SET | length")" -gt 0 ] || die "CWV_CPUS is empty"
[ "$(jq -n "$CWV_SET - ($CWV_SET - ($APP_SET + $LOAD_SET)) | length")" = 0 ] || die "CWV_CPUS overlaps APP_CPUS or LOAD_CPUS"
case " $CWV_ARGS " in *" --json "*) die "--json replaces bench.ts's Markdown report; leave it out of CWV_ARGS" ;; esac
[ -z "$PAGE_CACHE" ] || die "browser runs measure the stores as shipped; unset PAGE_CACHE"
for c in $CWV_LOADS; do case "$c" in *[!0-9]* | '') die "CWV_LOADS must be connection counts, got $c" ;; esac; done
DIR="$OUT/cwv/$TIER/$VARIANT"

read -r -d '' CWV_LIB <<'MACHINE' || true
# oha at $1 connections for CWV_LOAD_SECONDS (finish stops it), then CWV_SETTLE seconds of load alone.
load_start() {
  d rm -f "$LOAD_NAME" >/dev/null 2>&1 || true
  oha "$1" "$CWV_LOAD_SECONDS" >/dev/null
  pause "$CWV_SETTLE"
}
# bench.ts with both sites on the store: its stdout and stderr, and its exit code as the step's.
browser() {
  # shellcheck disable=SC2086 # CWV_CMD and CWV_ARGS are word lists
  set -- $CWV_CMD "--datastar=$URL" "--remix=$URL" "--runs=$CWV_RUNS" $CWV_ARGS
  if [ "$DRY_RUN" = 1 ]; then
    printf '+ cd %s && %s\n' "$CWV_DIR" "$*" >&3
    return 0
  fi
  cd "$CWV_DIR"
  "$@" 2>&1
}
# A JSON line (was oha still running, its exit, the store's state), then oha's report (level > 0).
finish() {
  running=false code=null
  if [ "$1" != 0 ]; then
    running=$(d inspect -f '{{.State.Running}}' "$LOAD_NAME")
    # SIGINT: oha prints its report and exits; SIGKILL after 30 s if it does not.
    d stop --signal=INT --time=30 "$LOAD_NAME" >/dev/null
    code=$(d wait "$LOAD_NAME")
  fi
  state=$(d inspect -f '{{.State.Pid}} {{.State.Running}} {{.State.OOMKilled}} {{.RestartCount}}' "$STORE_NAME")
  printf '{"oha_running_at_end":%s,"oha_exit":%s,"state":"%s"}\n' "$running" "${code:-null}" "$state"
  if [ "$1" != 0 ]; then
    d logs "$LOAD_NAME"
    d rm "$LOAD_NAME" >/dev/null
  fi
}
MACHINE
MACHINE_LIB="$MACHINE_LIB
$CWV_LIB"

echo "== cwv $TIER/$VARIANT: STORE=$STORE WORKERS=$WORKERS APP_CPUS=$APP_CPUS CWV_CPUS=$CWV_CPUS LOAD_CPUS=$LOAD_CPUS levels $CWV_LOADS ($MODE${VM:+ $VM})" >&2
resolve_image
if [ "$DRY_RUN" = 1 ]; then
  step setup
  step identity
  for c in $CWV_LOADS; do
    [ "$c" = 0 ] || step load_start "$c"
    step browser "$c"
    step finish "$c"
  done
  step teardown
  exit 0
fi

rm -rf "$DIR"
mkdir -p "$DIR"
trap 'step teardown > "$DIR/store.log" 2>/dev/null || true' EXIT
step setup > "$DIR/setup.tsv"
step identity > "$DIR/identity.tsv"
identity_json "$DIR"
main_pid=$(jq .container.pid "$DIR/identity.json")
stopped=
for c in $CWV_LOADS; do
  base=$(jq -cn --arg tier "$TIER" --arg variant "$VARIANT" --arg store "$STORE" --argjson workers "$WORKERS" \
    --arg app "$APP_CPUS" --arg cwv "$CWV_CPUS" --arg load "$LOAD_CPUS" --argjson level "$c" --argjson runs "$CWV_RUNS" \
    --arg args "$CWV_ARGS" --arg cache "$CACHE" --argjson as_shipped "$AS_SHIPPED" \
    '{tier: $tier, variant: $variant, store: $store, workers: $workers, level: $level,
      page_cache: null, cache: $cache, as_shipped: $as_shipped,
      app_cpus: $app, cwv_cpus: $cwv, load_cpus: $load, runs: $runs, cwv_args: $args}')
  if [ -n "$stopped" ]; then
    jq -c --arg at "$stopped" '. + {status: "not_run", reason: "bench.ts failed at level \($at)"}' <<<"$base" >> "$DIR/levels.jsonl"
    continue
  fi
  started=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  [ "$c" = 0 ] || step load_start "$c"
  code=0
  step browser "$c" > "$DIR/cwv-c$c.md" || code=$?
  ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  step finish "$c" > "$DIR/raw-c$c.txt"
  meta=$(head -n 1 "$DIR/raw-c$c.txt")
  oha=null
  if [ "$c" != 0 ]; then
    tail -n +2 "$DIR/raw-c$c.txt" > "$DIR/oha-c$c.json"
    if jq -e .summary "$DIR/oha-c$c.json" >/dev/null 2>&1; then oha=$(jq -c . "$DIR/oha-c$c.json"); fi
  fi
  rm "$DIR/raw-c$c.txt"
  report=false
  if grep -q '^## Desktop Cold Cache' "$DIR/cwv-c$c.md"; then report=true; fi
  jq -c --argjson m "$meta" --argjson oha "$oha" --argjson code "$code" --argjson report "$report" \
    --argjson pid "$main_pid" --arg started "$started" --arg ended "$ended" \
    --arg error "$(grep -m 1 -E '^[A-Za-z]+\.[A-Za-z]+: |Error: ' "$DIR/cwv-c$c.md" || true)" '
    ($m.state | split(" ")) as $st
    | . + {status: (if $code == 0 and $report then "ok" else "failed" end), bench_exit: $code, report: $report,
        error: (if $code == 0 and $report then null else $error end), started: $started, ended: $ended,
        oha_rps: (if $oha == null then null else
          ([($oha.statusCodeDistribution // {}) | to_entries[] | select(.key | startswith("2")) | .value] | add // 0)
          / $oha.summary.total | floor end),
        oha_exit: $m.oha_exit, state: $m.state,
        flags: [ (if .level > 0 and $oha == null then "oha_failed" else empty end),
                 (if .level > 0 and $m.oha_running_at_end != true then "oha_ended_early" else empty end),
                 (if ($st[0] | tonumber) != $pid or $st[1] != "true" or $st[2] != "false" then "store_changed" else empty end) ]}' \
    <<<"$base" >> "$DIR/levels.jsonl"
  echo "$VARIANT $TIER cwv c=$c $(tail -n 1 "$DIR/levels.jsonl")"
  if ! [ "$code" = 0 ] || [ "$report" != true ]; then
    stopped=$c
    echo "cwv: bench.ts failed at level $c (exit $code); higher levels are not run" >&2
  fi
  sleep 3
done
