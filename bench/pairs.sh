#!/usr/bin/env bash
# Correctness gate on the full catalog, before any timing: start each pair of stores from the seeded
# template volume (each on its own copy), run the content gate (preflight.sh) on both, and compare
# them with equiv.mjs (load and parity routes). Then the cache gate: every primary store in both
# page-cache modes on a fresh container of its own with PAGE_CACHE_PROBE=1, content gate, and
# cache-check.mjs. Not a measurement: no CPU pinning, ports published, and none of these containers
# is used for timing.
#
#   MODE=ssh VM=bench-vm DOCKER='sudo docker' REPO_DIR=dstarcomparison bench/pairs.sh
#   DRY_RUN=1 bench/pairs.sh                                          (prints the commands)
#
# REPO_DIR is this checkout on the machine (for preflight.sh, equiv.mjs, cache-check.mjs and the
# flake's pinned nodejs_24). Pairs:
#   - each store with its page cache on (A) and off (B), PAGE_CACHE=1 and 0: strict, except the
#     Datastar stores, whose cache adds an ETag (datastar-cache-etag in equiv-exceptions.json);
#   - the runtime pairs in both modes, with their documented exceptions: remix~remix-bun and
#     tuned~tuned-node;
#   - as shipped (PAGE_CACHE unset): remix~remix-bun-native and each JavaScript store against its
#     two-worker variant (strict).
# Every store runs from IMAGE's immutable ID (resolved once; the image must be loaded on the
# machine, it is never pulled). Output: $OUT/pairs/pairs.txt; exit 1 when any gate fails.
set -euo pipefail
cd "$(dirname "$0")/.."

VM="${VM:-}"
MODE="${MODE:-$([ -n "$VM" ] && echo ssh || echo local)}"
DOCKER="${DOCKER:-docker}"
REPO_DIR="${REPO_DIR:-$PWD}"
IMAGE="${IMAGE:-starmaster:latest}"
DATA_TEMPLATE="${DATA_TEMPLATE:-olwd-data}"
HELPER_IMAGE="${HELPER_IMAGE:-alpine:3.22@sha256:49340b346798875b5592e5d420241f2f9cfba5f47e62ebb1446a1b34734e898f}"
OUT="${OUT:-results/matrix-$(date +%Y%m%d)}"
DRY_RUN="${DRY_RUN:-0}"

# a b allow. A variant name is <store>[-w2][-cache-on|-cache-off]: WORKERS=2 with -w2, PAGE_CACHE=1
# or 0 with a cache suffix, PAGE_CACHE unset (as shipped) without one. allow is a pair of
# equiv-exceptions.json or -.
# shellcheck disable=SC2034 # passed to the machine by name
PAIRS="go-cache-on go-cache-off -
tuned-cache-on tuned-cache-off tuned-cache-on~tuned-cache-off
tuned-node-cache-on tuned-node-cache-off tuned-node-cache-on~tuned-node-cache-off
remix-cache-on remix-cache-off -
remix-bun-cache-on remix-bun-cache-off -
remix-cache-on remix-bun-cache-on remix~remix-bun
remix-cache-off remix-bun-cache-off remix~remix-bun
tuned-cache-on tuned-node-cache-on tuned~tuned-node
tuned-cache-off tuned-node-cache-off tuned~tuned-node
remix remix-bun-native remix~remix-bun-native
remix remix-w2 -
remix-bun remix-bun-w2 -
tuned tuned-w2 -
tuned-node tuned-node-w2 -"
# The cache gate: store and expected mode; each runs as <store>-cache-<mode>-probe.
# shellcheck disable=SC2034 # passed to the machine by name
GATE="go tuned tuned-node remix remix-bun"

read -r -d '' MACHINE <<'MACHINE' || true
set -eu
cd "$REPO_DIR"
d() { if [ "$DRY_RUN" = 1 ]; then echo "+ $DOCKER $*" >&2; else $DOCKER "$@"; fi; }
run() { if [ "$DRY_RUN" = 1 ]; then echo "+ $*" >&2; else "$@"; fi; }
cleanup() { for n in $started; do d rm -f "olwd-pair-$n" >/dev/null 2>&1 || true; d volume rm -f "olwd-pair-$n" >/dev/null 2>&1 || true; done; }
started=""
trap cleanup EXIT
image=$(d image inspect --format '{{.Id}}' "$IMAGE") ||
  { echo "pairs: image $IMAGE is not loaded on the machine (docker load < result); it is never pulled" >&2; exit 1; }
[ "$DRY_RUN" != 1 ] || image=sha256:dry-run-id-of-image
echo "image $IMAGE $image"
start() { # start NAME PORT: store, workers, page cache and probe from the name
  name=$1 port=$2 v=$1 workers=1
  env=()
  case "$v" in *-probe) env+=(-e PAGE_CACHE_PROBE=1) v=${v%-probe} ;; esac
  case "$v" in *-cache-on) env+=(-e PAGE_CACHE=1) v=${v%-cache-on} ;; *-cache-off) env+=(-e PAGE_CACHE=0) v=${v%-cache-off} ;; esac
  case "$v" in *-w2) workers=2 v=${v%-w2} ;; esac
  started="$started $name"
  d rm -f "olwd-pair-$name" >/dev/null 2>&1 || true
  d volume rm -f "olwd-pair-$name" >/dev/null 2>&1 || true
  d volume create "olwd-pair-$name" >/dev/null
  d run --rm -v "$DATA_TEMPLATE:/from:ro" -v "olwd-pair-$name:/to" "$HELPER_IMAGE" cp -a /from/. /to/
  d run -d --pull=never --name "olwd-pair-$name" --memory=6g -p "127.0.0.1:$port:8080" \
    -e STORE="$v" -e WORKERS="$workers" ${env[@]+"${env[@]}"} -v "olwd-pair-$name:/data" "$image" >/dev/null
  [ "$DRY_RUN" = 1 ] && return 0
  i=0
  until [ "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port/")" = 200 ]; do
    i=$((i + 1)); [ "$i" -lt 300 ] || { echo "$name did not answer 200 within 300 s" >&2; return 1; }; sleep 1
  done
}
node_() { run nix shell --inputs-from . nixpkgs#nodejs_24 -c node "$@"; }
status=0
# The loops run in this shell (not a pipe's subshell), so the EXIT trap sees what they started; the
# pairs come in on fd 3 and the loop's stdin is /dev/null, so nothing in it reads this script.
while read -r a b allow <&3; do
  echo "== $a ~ $b ($allow)"
  start "$a" 18081
  [ "$b" = "$a" ] || start "$b" 18082
  for v in "$a" "$b"; do
    port=18081; [ "$v" = "$a" ] || port=18082
    echo "-- preflight $v"
    run sh bench/preflight.sh "http://127.0.0.1:$port" || status=1
  done
  if [ "$b" != "$a" ]; then
    for routes in load parity; do
      echo "-- equiv $a~$b $routes"
      if [ "$allow" = - ]; then node_ bench/equiv.mjs http://127.0.0.1:18081 http://127.0.0.1:18082 --routes=$routes || status=1
      else node_ bench/equiv.mjs http://127.0.0.1:18081 http://127.0.0.1:18082 --routes=$routes --allow="$allow" || status=1; fi
    done
  fi
  cleanup; started=""
  echo "== status $status"
done 3<<<"$PAIRS" </dev/null
for s in $GATE; do
  for m in on off; do
    echo "== cache gate $s $m"
    start "$s-cache-$m-probe" 18081
    echo "-- preflight $s-cache-$m-probe"
    run sh bench/preflight.sh http://127.0.0.1:18081 || status=1
    echo "-- cache-check $s $m"
    node_ bench/cache-check.mjs http://127.0.0.1:18081 "$s" "$m" || status=1
    cleanup; started=""
    echo "== status $status"
  done
done </dev/null
MACHINE

mkdir -p "$OUT/pairs"
{
  for v in DRY_RUN DOCKER REPO_DIR IMAGE DATA_TEMPLATE HELPER_IMAGE PAIRS GATE; do printf '%s=%q\n' "$v" "${!v}"; done
  printf '%s\n' "$MACHINE"
} | if [ "$MODE" = ssh ]; then ssh -o BatchMode=yes "$VM" bash -s; else bash -s; fi | tee "$OUT/pairs/pairs.txt"
grep -q '^== status 0$' <(tail -n 1 "$OUT/pairs/pairs.txt") || { echo "pairs: a gate failed (see $OUT/pairs/pairs.txt)" >&2; exit 1; }
