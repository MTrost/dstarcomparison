#!/usr/bin/env bash
# The full server matrix, REPS times. Primary: the 20 configurations go, tuned, tuned-node, remix
# and remix-bun x page cache on and off (PAGE_CACHE=1|0, passed explicitly) x 1 vCPU (APP_CPUS_1)
# and 2 vCPUs (APP_CPUS_2), one worker each. Extras, as shipped (PAGE_CACHE unset) and labelled
# apart: tuned, tuned-node, remix and remix-bun as two workers at 2 vCPUs, and with
# INCLUDE_NATIVE=1 remix-bun-native at both tiers. Each repetition runs the list in its own
# shuffled order (seed and config ids in $OUT/order.json) and is framed by a vCPU probe before and
# after. bench/meta.sh runs once at the start. A failed run is recorded in $OUT/runs.jsonl and the
# matrix goes on. Before anything runs, every configuration's output directory (as bench/ramp.sh
# computes it) must be distinct.
#
#   REPS=5 LOAD_CPUS=2-7 MODE=ssh VM=bench-vm DOCKER='sudo docker' bench/matrix.sh
#   DRY_RUN=1 REPS=2 LOAD_CPUS=2-3 bench/matrix.sh      (prints the plan and every command)
#
# Everything bench/ramp.sh reads (LOADS, SECONDS_PER, WARMUP_*, MEMORY, IMAGE, DATA_TEMPLATE,
# OHA_IMAGE, HELPER_IMAGE, STORE_NET, MODE, VM, DOCKER) passes through. IMAGE is resolved once to
# its immutable ID (it must be loaded on the machine, it is never pulled); meta.sh and every run
# get that ID as IMAGE_ID.
set -euo pipefail
cd "$(dirname "$0")/.."

REPS="${REPS:-5}"
SEED="${SEED:-$(date +%s)}"
APP_CPUS_1="${APP_CPUS_1:-0}"
APP_CPUS_2="${APP_CPUS_2:-0,1}"
LOAD_CPUS="${LOAD_CPUS:?set LOAD_CPUS to the vCPUs of the load generator, e.g. 2-7}"
INCLUDE_NATIVE="${INCLUDE_NATIVE:-0}"
DRY_RUN="${DRY_RUN:-0}"
OUT="${OUT:-results/matrix-$(date +%Y%m%d)}"
export OUT LOAD_CPUS DRY_RUN
# A PAGE_CACHE from the caller would leak into the extras; every run sets its own.
unset PAGE_CACHE

# kind:tier:APP_CPUS:STORE:WORKERS:PAGE_CACHE (empty = unset, as shipped)
RUNS=()
for tier in "1vcpu:$APP_CPUS_1" "2vcpu:$APP_CPUS_2"; do
  for store in go tuned tuned-node remix remix-bun; do
    for cache in 1 0; do RUNS+=("primary:$tier:$store:1:$cache"); done
  done
  [ "$INCLUDE_NATIVE" != 1 ] || RUNS+=("extra:$tier:remix-bun-native:1:")
done
for store in tuned tuned-node remix remix-bun; do RUNS+=("extra:2vcpu:$APP_CPUS_2:$store:2:"); done

# Each run's config id, <tier>/<variant> of its output directory, from bench/ramp.sh itself
# (sourcing it runs nothing), plus its cache mode and whether that is the store as shipped.
config() { # kind:tier:app:store:workers:cache
  local kind tier app store workers cache
  IFS=: read -r kind tier app store workers cache <<<"$1"
  # shellcheck source=/dev/null disable=SC2153 # checked on its own; TIER, VARIANT, CACHE, AS_SHIPPED are its
  (export STORE="$store" WORKERS="$workers" APP_CPUS="$app" PAGE_CACHE="$cache" && . bench/ramp.sh &&
    jq -c -n --arg kind "$kind" --arg tier "$tier" --arg app "$app" --arg store "$store" --argjson workers "$workers" \
      --arg page_cache "$cache" --arg cache "$CACHE" --argjson as_shipped "$AS_SHIPPED" --arg id "$TIER/$VARIANT" \
      '{id: $id, kind: $kind, tier: $tier, app_cpus: $app, store: $store, workers: $workers,
        page_cache: (if $page_cache == "" then null else $page_cache end), cache: $cache, as_shipped: $as_shipped}')
}
CONFIGS=$(for run in "${RUNS[@]}"; do config "$run"; done | jq -s -c .)
DUPLICATES=$(jq -r '[group_by(.id)[] | select(length > 1) | .[0].id] | join(" ")' <<<"$CONFIGS")
[ -z "$DUPLICATES" ] || { echo "matrix: configurations share an output directory: $DUPLICATES" >&2; exit 1; }
[ "$(jq '[.[] | select(.kind == "primary")] | length' <<<"$CONFIGS")" = 20 ] ||
  { echo "matrix: expected 20 primary configurations" >&2; exit 1; }

# One shuffled order of the config ids per repetition (awk's srand/rand with seed SEED+rep).
shuffled() { jq -r '.[].id' <<<"$CONFIGS" | awk -v s="$1" 'BEGIN { srand(s) } { print rand() "\t" $0 }' | sort -n | cut -f 2-; }
ORDER=$(for rep in $(seq 1 "$REPS"); do
  shuffled $((SEED + rep)) | jq -R -s -c --argjson rep "$rep" --argjson seed $((SEED + rep)) \
    '{rep: $rep, seed: $seed, order: [split("\n")[] | select(length > 0)]}'
done | jq -s -c --argjson seed "$SEED" --arg awk "$(awk --version 2>&1 | head -n 1 || true)" --argjson configs "$CONFIGS" \
  '{seed: $seed, shuffle: "awk srand(seed + rep), sort by rand()", awk: $awk, configs: $configs, reps: .}')

# bench/ramp.sh's resolve_image, with a placeholder store (sourcing ramp.sh runs nothing else).
# shellcheck source=/dev/null # checked on its own; following it here flags its settings as lost
IMAGE_ID=$(export STORE=go APP_CPUS="$APP_CPUS_1" && . bench/ramp.sh && resolve_image && echo "$IMAGE_ID")
export IMAGE_ID

if [ "$DRY_RUN" = 1 ]; then
  echo "# IMAGE_ID=$IMAGE_ID" >&2
  echo "# configurations: $(jq '[.[] | select(.kind == "primary")] | length' <<<"$CONFIGS") primary, $(jq '[.[] | select(.kind == "extra")] | length' <<<"$CONFIGS") extras" >&2
  jq -r '.[] | "#   \(.kind)\t\(.id)\tPAGE_CACHE=\(.page_cache // "unset")\tcache \(.cache)\(if .as_shipped then ", as shipped" else "" end)"' <<<"$CONFIGS" >&2
  echo "# order.json" >&2
  jq -r '.reps[] | "rep \(.rep) (seed \(.seed)): " + (.order | join(" "))' <<<"$ORDER" >&2
  echo "+ OUT=$OUT bench/meta.sh" >&2
else
  mkdir -p "$OUT"
  echo "$ORDER" | jq . > "$OUT/order.json"
  bench/meta.sh || echo '{"run":"meta","status":"failed"}' >> "$OUT/runs.jsonl"
fi

probe() { # rep when
  if [ "$DRY_RUN" = 1 ]; then
    bench/vcpu-probe.sh
  else
    mkdir -p "$OUT/vcpu-probe"
    bench/vcpu-probe.sh > "$OUT/vcpu-probe/r$1-$2.json" ||
      jq -c -n --argjson rep "$1" --arg when "$2" '{rep: $rep, run: "vcpu-probe", when: $when, status: "failed"}' >> "$OUT/runs.jsonl"
  fi
}

for rep in $(seq 1 "$REPS"); do
  APP_CPUS="$APP_CPUS_2" BUSY_LOAD=1 probe "$rep" before
  for id in $(jq -r --argjson rep "$rep" '.reps[] | select(.rep == $rep) | .order[]' <<<"$ORDER"); do
    cfg=$(jq -c --arg id "$id" '.[] | select(.id == $id)' <<<"$CONFIGS")
    IFS=: read -r app store workers cache <<<"$(jq -r '"\(.app_cpus):\(.store):\(.workers):\(.page_cache // "")"' <<<"$cfg")"
    started=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    code=0
    STORE="$store" WORKERS="$workers" APP_CPUS="$app" PAGE_CACHE="$cache" REP="$rep" bench/ramp.sh || code=$?
    if [ "$DRY_RUN" != 1 ]; then
      jq -c -n --argjson cfg "$cfg" --argjson rep "$rep" --argjson code "$code" --arg started "$started" \
        --arg ended "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
        '{rep: $rep} + $cfg + {status: (if $code == 0 then "ok" else "failed" end), exit: $code, started: $started, ended: $ended}' >> "$OUT/runs.jsonl"
    fi
    [ "$code" = 0 ] || echo "matrix: $id rep $rep failed (exit $code), continuing" >&2
  done
  APP_CPUS="$APP_CPUS_2" BUSY_LOAD=1 probe "$rep" after
done
[ "$DRY_RUN" = 1 ] || echo "matrix: done; $OUT/runs.jsonl lists every run; python3 bench/summary.py $OUT" >&2
