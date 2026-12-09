#!/usr/bin/env bash
# Usable capacity of the allocated vCPUs: a CPU-bound loop (busybox awk in the pinned helper image)
# runs for PROBE_SECONDS pinned with docker --cpuset-cpus to each app vCPU alone, then to all
# APP_CPUS with one worker per vCPU. It prints operations per second and the ratio of the
# all-vCPU run to the first vCPU alone: how much usable capacity the 2 allocated vCPUs give
# compared to one. It says nothing about physical cores or SMT placement; a ratio well below 2
# only says the second vCPU adds less than a full vCPU of work here.
# With LOAD_CPUS set and BUSY_LOAD=1 it repeats both while the same loop keeps LOAD_CPUS busy.
#
#   APP_CPUS=0,1 MODE=ssh VM=bench-vm DOCKER='sudo docker' bench/vcpu-probe.sh > probe.json
#   DRY_RUN=1 APP_CPUS=0,1 LOAD_CPUS=2-3 BUSY_LOAD=1 bench/vcpu-probe.sh   (prints the commands)
set -euo pipefail
cd "$(dirname "$0")/.."

APP_CPUS="${APP_CPUS:-0,1}"
LOAD_CPUS="${LOAD_CPUS:-}"
BUSY_LOAD="${BUSY_LOAD:-0}"
PROBE_SECONDS="${PROBE_SECONDS:-10}"
VM="${VM:-}"
MODE="${MODE:-$([ -n "$VM" ] && echo ssh || echo local)}"
DOCKER="${DOCKER:-docker}"
HELPER_IMAGE="${HELPER_IMAGE:-alpine:3.22@sha256:49340b346798875b5592e5d420241f2f9cfba5f47e62ebb1446a1b34734e898f}"
DRY_RUN="${DRY_RUN:-0}"
case "$MODE" in local) ;; ssh) [ -n "$VM" ] || { echo "vcpu-probe: MODE=ssh needs VM" >&2; exit 1; } ;; *) echo "vcpu-probe: MODE must be local or ssh" >&2; exit 1 ;; esac
case "$HELPER_IMAGE" in *@sha256:*) ;; *) echo "vcpu-probe: HELPER_IMAGE must be pinned by digest" >&2; exit 1 ;; esac
[ "$BUSY_LOAD" != 1 ] || [ -n "$LOAD_CPUS" ] || { echo "vcpu-probe: BUSY_LOAD=1 needs LOAD_CPUS" >&2; exit 1; }
APP_SET=$(jq -cn --arg s "$APP_CPUS" '$s | split(",") | map(split("-") | map(tonumber)
  | if length == 2 then [range(.[0]; .[1] + 1)] else . end) | flatten | unique')
LOAD_N=$(jq -n --arg s "$LOAD_CPUS" '$s | if . == "" then 0 else split(",") | map(split("-") | map(tonumber)
  | if length == 2 then [range(.[0]; .[1] + 1)] else . end) | flatten | unique | length end')

# The machine side prints one line per measurement: "<phase> <cpus> <ops> <seconds>" per worker.
read -r -d '' MACHINE <<'MACHINE' || true
# shellcheck disable=SC2016 # the loop runs inside the container
set -euo pipefail
exec 3>&2
d() {
  if [ "$DRY_RUN" = 1 ]; then
    { printf '+ %s' "$DOCKER"; for a in "$@"; do
        case "$a" in
          *\'*) printf ' %q' "$a" ;;
          *[!A-Za-z0-9_./:=,@%+-]* | '') printf " '%s'" "$a" ;;
          *) printf ' %s' "$a" ;;
        esac
      done; echo; } >&3
    return 0
  fi
  # shellcheck disable=SC2086 # DOCKER may be "sudo docker"
  $DOCKER "$@"
}
# N workers, each counting million-iteration chunks of integer work until SECONDS have passed.
LOOP='for w in $(seq $N); do awk -v secs=$S '\''function now(l, a) { getline l < "/proc/uptime"; close("/proc/uptime"); split(l, a, " "); return a[1] + 0 }
BEGIN { t0 = now(); n = 0; do { for (i = 0; i < 1000000; i++) x += i % 7; n++; t = now() } while (t - t0 < secs); printf "%.0f %.2f\n", n * 1000000, t - t0 }'\'' & done; wait'
measure() { # phase cpus workers: one line per worker, or the probe fails
  out=$(d run --rm --name olwd-vcpu --cpuset-cpus="$2" -e N="$3" -e S="$PROBE_SECONDS" "$HELPER_IMAGE" sh -c "$LOOP")
  [ "$DRY_RUN" != 1 ] || return 0
  n=$(printf '%s\n' "$out" | awk 'NF == 2 && $1 > 0 && $2 > 0 { n++ } END { print n + 0 }')
  [ "$n" = "$3" ] || { echo "vcpu-probe: $1 on vCPUs $2: $n of $3 workers reported a result" >&2; exit 1; }
  printf '%s\n' "$out" | while read -r ops secs; do echo "$1 $2 $ops $secs"; done
}
phase() { # phase: each app vCPU alone, then all app vCPUs with one worker each
  for c in $APP_LIST; do measure "$1" "$c" 1; done
  [ "$NAPP" -lt 2 ] || measure "$1" "$APP_CPUS" "$NAPP"
}
# The probe's containers go on every exit of this script, an interrupted or failed one included.
cleanup() { d rm -f olwd-busy olwd-vcpu >/dev/null 2>&1 || true; }
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
cleanup
phase idle
if [ "$BUSY_LOAD" = 1 ]; then
  # Busy for as long as the load_busy phase needs (its runs plus 10 s each to start a container),
  # then it ends and removes itself even if nothing else does.
  runs=$((NAPP + (NAPP > 1 ? 1 : 0)))
  d run -d --rm --name olwd-busy --cpuset-cpus="$LOAD_CPUS" -e N="$LOAD_N" -e S=$((runs * (PROBE_SECONDS + 10))) \
    "$HELPER_IMAGE" sh -c "$LOOP" >/dev/null
  phase load_busy
fi
MACHINE

run() {
  {
    printf '%s=%q\n' DRY_RUN "$DRY_RUN" DOCKER "$DOCKER" HELPER_IMAGE "$HELPER_IMAGE" APP_CPUS "$APP_CPUS" \
      APP_LIST "$(jq -r 'map(tostring) | join(" ")' <<<"$APP_SET")" NAPP "$(jq length <<<"$APP_SET")" \
      LOAD_CPUS "$LOAD_CPUS" LOAD_N "$LOAD_N" BUSY_LOAD "$BUSY_LOAD" PROBE_SECONDS "$PROBE_SECONDS"
    printf '%s\n' "$MACHINE"
  } | if [ "$DRY_RUN" = 1 ]; then
    echo "# $([ "$MODE" = ssh ] && echo "ssh -o BatchMode=yes $VM bash -s" || echo "bash -s"): vcpu-probe" >&2
    bash -s >/dev/null
  elif [ "$MODE" = ssh ]; then
    ssh -o BatchMode=yes "$VM" bash -s
  else
    bash -s
  fi
}

if [ "$DRY_RUN" = 1 ]; then run; exit 0; fi
# Every phase must have the one-worker run of each app vCPU and, with two or more, the run on all of
# them with one worker each; the ratio is against the first app vCPU. Anything missing fails.
expect=$(jq -c --arg app "$APP_CPUS" '[.[] | tostring | {cpus: ., workers: 1}]
  + (if length > 1 then [{cpus: $app, workers: length}] else [] end)' <<<"$APP_SET")
phases='["idle"]'
[ "$BUSY_LOAD" != 1 ] || phases='["idle","load_busy"]'
json=$(run | jq -R -s -c --arg app "$APP_CPUS" --arg load "$LOAD_CPUS" --argjson secs "$PROBE_SECONDS" \
  --arg date "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --arg image "$HELPER_IMAGE" --argjson expect "$expect" \
  --argjson phases "$phases" --arg first "$(jq -r '.[0]' <<<"$APP_SET")" '
  [split("\n")[] | select(length > 0) | split(" ") | {phase: .[0], cpus: .[1], ops: (.[2] | tonumber), seconds: (.[3] | tonumber)}]
  | group_by(.phase) | map({key: .[0].phase, value: (
      group_by(.cpus) | map({cpus: .[0].cpus, workers: length,
        ops_per_s: (map(.ops / .seconds) | add | round)}) ) }) | from_entries
  | . as $r
  | ($phases[] as $p | $expect[] as $e
     | if ($r[$p] // [] | map(select(.cpus == $e.cpus and .workers == $e.workers)) | length) == 1 then empty
       else error("vcpu-probe: phase \($p) has no complete run on vCPUs \($e.cpus) with \($e.workers) worker(s)") end)
  , $r
  | map_values(
      (map(select(.cpus == $first and .workers == 1)) | first) as $one | (map(select(.cpus == $app)) | first) as $all
      | {runs: ., one_vcpu_ops_per_s: $one.ops_per_s, all_vcpus_ops_per_s: $all.ops_per_s,
         ratio: (if $one.ops_per_s > 0 then ($all.ops_per_s / $one.ops_per_s * 100 | round / 100) else null end)})
  | {date: $date, app_cpus: $app, load_cpus: $load, seconds: $secs, helper_image: $image,
     meaning: "usable capacity of the allocated vCPUs (\($app)) relative to one of them; no statement about physical cores or SMT placement"} + .')
echo "$json"
jq -r '"vcpu-probe: \(.app_cpus): one vCPU \(.idle.one_vcpu_ops_per_s) ops/s, all \(.idle.all_vcpus_ops_per_s) ops/s, ratio \(.idle.ratio) (usable capacity of the allocated vCPUs, no physical-core claim)"
    + (if .load_busy then "; with LOAD_CPUS busy: ratio \(.load_busy.ratio)" else "" end)' <<<"$json" >&2
