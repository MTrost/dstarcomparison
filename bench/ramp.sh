#!/usr/bin/env bash
# One store, one vCPU tier, one repetition: the letter's server ramp (bench/vm-ramp.sh, kept as it
# was) generalized to any set of app and load-generator vCPUs. Per repetition it
#   1. starts the store in a fresh container (STORE, WORKERS, --cpuset-cpus=APP_CPUS,
#      --memory=MEMORY; GOMAXPROCS = number of APP_CPUS for go) from IMAGE's immutable ID
#      (--pull=never) on a fresh copy of the seeded template volume, and waits for 200 on / and on
#      the five load routes,
#   2. checks its identity (image, command line, working directory, runtime, process and thread
#      count, CPU affinity of every process in the container's cgroup) and the catalog content of
#      the five load routes (bench/preflight.sh with bench/routes-expect.tsv), and fails the run
#      when STORE, WORKERS, the entry or the cpuset do not match or a route lacks its content,
#   3. warms up (WARMUP_SECONDS at WARMUP_CONNS, not recorded),
#   4. runs oha pinned to LOAD_CPUS once per level in LOADS with the letter's flags and URL list,
#      and writes the letter's fields plus app/load vCPU busy time, steal, the load generator's own
#      CPU, the store's processes and threads, and each store process's CPU time (procs_cpu).
#
# Every step runs "on the machine" as plain bash + docker: here (MODE=local) or on the test VM
# over ssh (MODE=ssh, VM=<ssh host>). Host-level reads (/proc/stat, the cgroup v2 tree, /proc/<pid>)
# go through a small privileged helper container (--pid=host, host cgroup tree mounted read-only)
# pinned to LOAD_CPUS, so they work the same on a Linux VM and on Docker Desktop.
#
#   STORE=go APP_CPUS=0,1 LOAD_CPUS=4-7 MODE=ssh VM=bench-vm DOCKER='sudo docker' bench/ramp.sh
#   DRY_RUN=1 STORE=tuned WORKERS=2 APP_CPUS=0,1 LOAD_CPUS=2-3 bench/ramp.sh   (prints the commands)
#
# PAGE_CACHE=1|0 turns the store's page cache on or off (passed to the container); empty or unset
# runs the store as shipped (Datastar and Go cache, Remix renders every request).
#
# Output: $OUT/<tier>/<variant>/r<REP>/ with server-c<conns>.json (one line, the result),
# oha-c<conns>.json (oha's raw report), probe-c<conns>.json (raw CPU/memory samples),
# identity.json, setup.tsv and store.log. <tier> is "<n>vcpu", <variant> is STORE, plus -w<n>
# when WORKERS > 1, plus -cache-on or -cache-off when PAGE_CACHE is set.
set -euo pipefail
cd "$(dirname "$0")/.."

STORE="${STORE:?set STORE to go, tuned, tuned-node, remix, remix-bun or remix-bun-native}"
WORKERS="${WORKERS:-1}"
APP_CPUS="${APP_CPUS:-0}"
LOAD_CPUS="${LOAD_CPUS:?set LOAD_CPUS to the vCPUs of the load generator, e.g. 4-7}"
LOADS="${LOADS:-1 16 64 256 1024 2048}"
SECONDS_PER="${SECONDS_PER:-15}"
WARMUP_SECONDS="${WARMUP_SECONDS:-15}"
WARMUP_CONNS="${WARMUP_CONNS:-64}"
MEMORY="${MEMORY:-6g}"
IMAGE="${IMAGE:-starmaster:latest}"
# IMAGE's immutable ID (resolve_image); bench/matrix.sh resolves it once and passes it on.
IMAGE_ID="${IMAGE_ID:-}"
DATA_TEMPLATE="${DATA_TEMPLATE:-olwd-data}"
OUT="${OUT:-results/matrix-$(date +%Y%m%d)}"
REP="${REP:-1}"
VM="${VM:-}"
MODE="${MODE:-$([ -n "$VM" ] && echo ssh || echo local)}"
DOCKER="${DOCKER:-docker}"
# oha 1.17.0 and alpine 3.22, multi-arch index digests (amd64 and arm64).
OHA_IMAGE="${OHA_IMAGE:-ghcr.io/hatoo/oha:1.17.0@sha256:9e8cd7468794d692acda410de42738aa1d2fa0268a5c56d1d58581874ee2b0eb}"
HELPER_IMAGE="${HELPER_IMAGE:-alpine:3.22@sha256:49340b346798875b5592e5d420241f2f9cfba5f47e62ebb1446a1b34734e898f}"
# host: the store shares the machine's network namespace, so oha reaches it over loopback with no
# proxy in between. publish: -p 8080:8080 as in the README (loopback traffic then goes through
# docker-proxy unless the daemon runs with userland-proxy disabled).
STORE_NET="${STORE_NET:-host}"
READY_TIMEOUT="${READY_TIMEOUT:-300}"
# Open-file limit (soft and hard) of the store and oha containers. Docker's default soft limit of
# 1024 caps oha below 1024 connections (EMFILE on its side) and stores that do not raise it.
NOFILE="${NOFILE:-65536}"
EXPECT_PROCS="${EXPECT_PROCS:-}"
# 1 = page cache on, 0 = off, empty = not passed (the store as shipped).
PAGE_CACHE="${PAGE_CACHE:-}"
DRY_RUN="${DRY_RUN:-0}"
# The letter's five load routes (bench/vm-ramp.sh). Passed to the machine by name, as are NET_ARG
# and EXTRA_ENV (see step).
# shellcheck disable=SC2034
ROUTES="/ /art-books-and-educational-materials /products/anatomy-and-figure-drawing
/products/anatomy-and-figure-drawing/3d-anatomy-models
/products/drawing-accessories/Zipper-Cases/canvas-zipper-tool-bag"
# The content gate, run inside the helper before anything is timed (see bench/preflight.sh).
# shellcheck disable=SC2034
PREFLIGHT_SH=$(cat bench/preflight.sh)
# shellcheck disable=SC2034
ROUTES_EXPECT=$(cat bench/routes-expect.tsv)

die() { echo "ramp: $*" >&2; exit 1; }
# Per store (nix/image.nix): the runtime; the executables of its application processes (EXES, JSON;
# Go's wrapProgram execs bin/.data-faster-go-wrapped); helper processes allowed next to them
# (HELPERS, JSON: tsx's esbuild service under tuned-node); and the entry every application process
# runs, with the directory it runs in (go: its -listen and -db flags instead).
HELPERS='[]' ENTRY='' APP_DIR=''
case "$STORE" in
  go) RUNTIME=data-faster-go ;;
  tuned) RUNTIME=bun ENTRY=src/index.ts APP_DIR=/share/starmaster-tuned ;;
  tuned-node) RUNTIME=node ENTRY=src/node/server.ts APP_DIR=/share/starmaster-tuned HELPERS='["esbuild"]' ;;
  remix) RUNTIME=node ENTRY=server.ts APP_DIR=/demos/starmaster ;;
  remix-bun) RUNTIME=bun ENTRY=server.ts APP_DIR=/demos/starmaster ;;
  remix-bun-native) RUNTIME=bun ENTRY=server-bun-native.ts APP_DIR=/demos/starmaster ;;
  *) die "unknown STORE $STORE" ;;
esac
if [ "$STORE" = go ]; then EXES='["data-faster-go",".data-faster-go-wrapped"]'; else EXES="[\"$RUNTIME\"]"; fi
case "$WORKERS" in 1 | 2) ;; *) die "WORKERS must be 1 or 2" ;; esac
[ "$STORE" != go ] || [ "$WORKERS" = 1 ] || die "WORKERS applies to the JavaScript stores only"
case "$PAGE_CACHE" in '' | 0 | 1) ;; *) die "PAGE_CACHE must be 1, 0 or empty (as shipped)" ;; esac
# The page cache as shipped: Datastar (tuned, tuned-node) and Go cache rendered catalog pages, Remix
# renders every request. CACHE is what this run gets; AS_SHIPPED says whether that is the default.
case "$STORE" in go | tuned | tuned-node) SHIPPED_CACHE=on ;; *) SHIPPED_CACHE=off ;; esac
case "$PAGE_CACHE" in 1) CACHE=on ;; 0) CACHE=off ;; *) CACHE=$SHIPPED_CACHE ;; esac
if [ "$CACHE" = "$SHIPPED_CACHE" ]; then AS_SHIPPED=true; else AS_SHIPPED=false; fi
# shellcheck disable=SC2034 # passed to the machine by name
CACHE_ENV="${PAGE_CACHE:+PAGE_CACHE=$PAGE_CACHE}"
case "$MODE" in local) ;; ssh) [ -n "$VM" ] || die "MODE=ssh needs VM" ;; *) die "MODE must be local or ssh" ;; esac
# shellcheck disable=SC2034
case "$STORE_NET" in host) NET_ARG=--network=host ;; publish) NET_ARG=--publish=8080:8080 ;; *) die "STORE_NET must be host or publish" ;; esac
case "$OHA_IMAGE" in *@sha256:*) ;; *) die "OHA_IMAGE must be pinned by digest (name@sha256:...)" ;; esac
case "$HELPER_IMAGE" in *@sha256:*) ;; *) die "HELPER_IMAGE must be pinned by digest (name@sha256:...)" ;; esac

# vCPU lists ("0,1", "4-7", "0-1,4") as sorted JSON arrays of numbers.
JQ_CPUS='def cpus: if . == null or . == "" then [] else split(",") | map(split("-") | map(tonumber)
  | if length == 2 then [range(.[0]; .[1] + 1)] else . end) | flatten | unique end;'
APP_SET=$(jq -cn --arg s "$APP_CPUS" "$JQ_CPUS"' $s | cpus')
LOAD_SET=$(jq -cn --arg s "$LOAD_CPUS" "$JQ_CPUS"' $s | cpus')
NAPP=$(jq -n "$APP_SET | length")
[ "$NAPP" -gt 0 ] || die "APP_CPUS is empty"
[ "$(jq -n "$LOAD_SET | length")" -gt 0 ] || die "LOAD_CPUS is empty"
[ "$(jq -n "$APP_SET - ($APP_SET - $LOAD_SET) | length")" = 0 ] || die "APP_CPUS and LOAD_CPUS overlap"
if [ "$STORE" = go ]; then EXTRA_ENV="GOMAXPROCS=$NAPP"; else EXTRA_ENV="WORKERS=$WORKERS"; fi
# Application processes the identity check accepts: one per worker, plus a primary that only supervises.
# nix/cluster.mjs always keeps its primary, so WORKERS=2 means exactly 3.
if [ -n "$EXPECT_PROCS" ]; then :; elif [ "$WORKERS" = 1 ]; then EXPECT_PROCS=1; else EXPECT_PROCS=$((WORKERS + 1)); fi
TIER="${NAPP}vcpu"
VARIANT="$STORE$([ "$WORKERS" = 1 ] || echo "-w$WORKERS")${PAGE_CACHE:+-cache-$CACHE}"
DIR="$OUT/$TIER/$VARIANT/r$REP"

# The machine side. Every step is a fresh `bash -s` (local or over ssh) that gets the variables
# below, this library and one `main <step>` line.
read -r -d '' MACHINE_LIB <<'MACHINE' || true
set -eu
STORE_NAME=olwd-store PROBE=olwd-probe LOAD_NAME=olwd-load RUN_VOL=olwd-run BENCH_VOL=olwd-bench
URL=http://127.0.0.1:8080
exec 3>&2
# docker, or with DRY_RUN=1 the command it would run (printed) and a placeholder as its output.
d() {
  if [ "$DRY_RUN" = 1 ]; then
    { printf '+ %s' "$DOCKER"; for a in "$@"; do
        case "$a" in
          *\'*) printf ' %q' "$a" ;;
          *[!A-Za-z0-9_./:=,@%+-]* | '') printf " '%s'" "$a" ;;
          *) printf ' %s' "$a" ;;
        esac
      done; echo; } >&3
    echo "<$1>"
    return 0
  fi
  # shellcheck disable=SC2086 # DOCKER may be "sudo docker"
  $DOCKER "$@"
}
pause() { [ "$DRY_RUN" = 1 ] || sleep "$1"; }
# oha with the letter's flags (detached, so the helper can read its cgroup); prints the container id.
oha() {
  d run -d --name "$LOAD_NAME" --network host --cpuset-cpus="$LOAD_CPUS" --ulimit "nofile=$NOFILE:$NOFILE" \
    -v "$BENCH_VOL:/bench:ro" "$OHA_IMAGE" \
    --no-tui --output-format json -z "${2}s" -c "$1" -H 'Accept-Encoding: br, gzip' --urls-from-file /bench/urls.txt
}
store_cg() { d exec "$PROBE" sh /probe.sh cg "$(d inspect -f '{{.Id}}' "$STORE_NAME")"; }
# The ID of IMAGE; the image must be loaded on the machine (docker load < result), it is never pulled.
image_id() {
  d image inspect --format '{{.Id}}' "$IMAGE" ||
    { echo "image $IMAGE is not loaded on the machine (docker load < result); it is never pulled" >&2; exit 1; }
}

setup() {
  d rm -f "$STORE_NAME" "$LOAD_NAME" "$PROBE" >/dev/null 2>&1 || true
  d volume inspect "$DATA_TEMPLATE" >/dev/null || { echo "no docker volume $DATA_TEMPLATE (the seeded template)" >&2; exit 1; }
  d volume rm -f "$RUN_VOL" "$BENCH_VOL" >/dev/null 2>&1 || true
  d volume create "$RUN_VOL" >/dev/null
  d volume create "$BENCH_VOL" >/dev/null
  d run --rm -v "$DATA_TEMPLATE:/from:ro" -v "$RUN_VOL:/to" "$HELPER_IMAGE" sh -c 'cp -a /from/. /to/ && ls -lAR /to' |
    while IFS= read -r l; do printf 'file\t%s\n' "$l"; done
  d run -d --name "$PROBE" --privileged --pid=host --network host --cpuset-cpus="$LOAD_CPUS" \
    -v /sys/fs/cgroup:/host/cgroup:ro -v "$BENCH_VOL:/bench" "$HELPER_IMAGE" sleep 2147483647 >/dev/null
  d exec -i "$PROBE" sh -c 'cat > /probe.sh' <<'PROBE'
# Runs inside the helper container (busybox sh): reads the machine's /proc and cgroup v2 tree.
set -eu
CG=/host/cgroup
cg_of() { # container id -> its cgroup directory (systemd: system.slice/docker-<id>.scope, cgroupfs: docker/<id>)
  dir=$(find "$CG" -maxdepth 6 -type d \( -name "docker-$1.scope" -o -name "$1" \) 2>/dev/null | head -n 1)
  if [ -z "$dir" ] || [ ! -e "$dir/cgroup.procs" ]; then echo "probe: no cgroup v2 directory for container $1" >&2; return 1; fi
  echo "$dir"
}
usage_us() { awk '/^usage_usec /{print $2}' "$1/cpu.stat"; }
status() { wget -S -O /dev/null -T 30 "$1" 2>&1 | awk '/^ *HTTP\//{print $2; exit}'; }
case "$1" in
  check) [ -e "$CG/cgroup.controllers" ] || { echo "probe: no cgroup v2 tree at /sys/fs/cgroup" >&2; exit 1; } ;;
  cg) cg_of "$2" ;;
  wait) # wait BASE TIMEOUT ROUTE...: until / answers 200, then the status of every route
    base=$2 timeout=$3
    shift 3
    i=0
    until [ "$(status "$base/")" = 200 ]; do
      i=$((i + 1))
      [ "$i" -lt "$timeout" ] || { echo "probe: $base/ did not answer 200 within ${timeout}s" >&2; exit 1; }
      sleep 1
    done
    for r in "$@"; do printf 'route\t%s\t%s\n' "$r" "$(status "$base$r")"; done ;;
  ident) # ident STORE_CG MAIN_PID: every process in the store's cgroup, and the main process's env
    while read -r p; do
      s=/proc/$p/status
      printf 'proc\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$p" "$(awk '/^PPid:/{print $2}' "$s")" \
        "$(awk '/^Threads:/{print $2}' "$s")" "$(awk '/^Cpus_allowed_list:/{print $2}' "$s")" \
        "$(readlink "/proc/$p/exe")" "$(readlink "/proc/$p/cwd")" "$(tr '\0' ' ' < "/proc/$p/cmdline")"
      printf 'nofile\t%s\t%s\n' "$p" "$(awk '/^Max open files/{print $4}' "/proc/$p/limits")"
    done < "$2/cgroup.procs"
    tr '\0' '\n' < "/proc/$3/environ" | awk '/^(STORE|WORKERS|GOMAXPROCS|NODE_ENV|PAGE_CACHE[A-Z_]*)=/{print "env\t" $0}'
    printf 'count\t%s\t%s\n' "$(wc -l < "$2/cgroup.procs")" "$(wc -l < "$2/cgroup.threads")" ;;
  snap) # snap FILE STORE_CG: uptime, the store's CPU time, busy/idle/steal jiffies of every vCPU,
    # pid, ppid, utime+stime (clock ticks) and command name of every store process
    case "$2" in */s1) rm -f /tmp/stop /tmp/samples ;; esac
    {
      read -r up _ < /proc/uptime
      echo "t $up"
      echo "store_us $(usage_us "$3")"
      # busy = user+nice+system+irq+softirq, idle = idle+iowait (as the letter), steal
      awk '/^cpu[0-9]/{print $1, $2+$3+$4+$7+$8, $5+$6, $9}' /proc/stat
      # /proc/<pid>/stat after "pid (comm) ": state ppid ... utime (12th) stime (13th)
      while read -r p; do
        awk -v p="$p" '{match($0, /\(.*\)/); c = substr($0, RSTART + 1, RLENGTH - 2)
          sub(/^.*\) /, ""); print "proc", p, $2, $12 + $13, c}' "/proc/$p/stat" 2>/dev/null || true
      done < "$3/cgroup.procs"
    } > "$2" ;;
  sample) # sample STORE_CG LOAD_ID: every 0.5 s until /tmp/stop exists
    lcg=$(cg_of "$3" 2>/dev/null) || lcg=
    while [ ! -e /tmp/stop ]; do
      read -r up _ < /proc/uptime
      lu=
      [ -z "$lcg" ] || lu=$(usage_us "$lcg" 2>/dev/null) || lu=
      echo "$up $(awk '/^anon /{print $2}' "$2/memory.stat") $(wc -l < "$2/cgroup.procs") $(wc -l < "$2/cgroup.threads") ${lu:--}"
      sleep 0.5
    done > /tmp/samples ;;
  report) # deltas between /tmp/s1 and /tmp/s2, peaks of /tmp/samples, as one JSON line
    touch /tmp/samples
    awk 'FNR == 1 { f++ }
      f == 1 && $1 == "proc" { p1[$2] = $4; next }
      f == 1 { a[$1] = $2; b[$1] = $3; c[$1] = $4; next }
      f == 2 && $1 == "proc" { np++; pid[np] = $2; pp[$2] = $3; p2[$2] = $4; cm[$2] = $5; next }
      f == 2 && $1 == "t" { t = $2 - a["t"]; next }
      f == 2 && $1 == "store_us" { su = $2 - a["store_us"]; next }
      f == 2 { cpus = cpus sep "\"" substr($1, 4) "\":[" ($2 - a[$1]) "," ($3 - b[$1]) "," ($4 - c[$1]) "]"; sep = ","; next }
      f == 3 { if ($2 > mem) mem = $2; if ($3 > pr) pr = $3; if ($4 > th) th = $4
               if ($5 != "-") { if (lt1 == "") { lt1 = $1; lu1 = $5 } lt2 = $1; lu2 = $5 } }
      END {
        # CPU seconds of each store process during the level (USER_HZ = 100 ticks per second on
        # Linux); a worker is a child of another store process, the primary its parent; esbuild
        # (the service of tsx under tuned-node) is a helper.
        for (i = 1; i <= np; i++) if (cm[pid[i]] != "esbuild" && pp[pid[i]] in p2) parent[pp[pid[i]]] = 1
        for (i = 1; i <= np; i++) {
          q = pid[i]
          role = (cm[q] == "esbuild") ? "helper" : (pp[q] in p2) ? "worker" : (q in parent) ? "primary" : "main"
          procs_cpu = procs_cpu (i > 1 ? "," : "") sprintf("{\"pid\":%d,\"ppid\":%d,\"role\":\"%s\",\"cpu_s\":%.2f}",
            q, pp[q], role, (p2[q] - ((q in p1) ? p1[q] : 0)) / 100)
        }
        printf "{\"t\":%.2f,\"store_us\":%.0f,\"cpus\":{%s},\"anon_peak\":%.0f,\"procs\":%d,\"threads\":%d,\"load\":%s,\"procs_cpu\":[%s]}\n",
              t, su, cpus, mem, pr, th, (lt1 == "" ? "null" : "[" lu1 "," lt1 "," lu2 "," lt2 "]"), procs_cpu }' /tmp/s1 /tmp/s2 /tmp/samples ;;
  *) echo "probe: unknown command $1" >&2; exit 64 ;;
esac
PROBE
  d exec "$PROBE" sh /probe.sh check
  for r in $ROUTES; do printf '%s%s\n' "$URL" "$r"; done | d exec -i "$PROBE" sh -c 'cat > /bench/urls.txt'
  # shellcheck disable=SC2086 # NET_ARG is one word
  d run -d --pull=never --name "$STORE_NAME" --cpuset-cpus="$APP_CPUS" --memory="$MEMORY" $NET_ARG \
    --ulimit "nofile=$NOFILE:$NOFILE" \
    -e STORE="$STORE" -e "$EXTRA_ENV" ${CACHE_ENV:+-e "$CACHE_ENV"} -v "$RUN_VOL:/data" "$IMAGE_ID" >/dev/null
  # shellcheck disable=SC2086 # ROUTES is a word list
  d exec "$PROBE" sh /probe.sh wait "$URL" "$READY_TIMEOUT" $ROUTES
  printf '%s\n' "$PREFLIGHT_SH" | d exec -i "$PROBE" sh -c 'cat > /bench/preflight.sh'
  printf '%s\n' "$ROUTES_EXPECT" | d exec -i "$PROBE" sh -c 'cat > /bench/routes-expect.tsv'
  d exec "$PROBE" sh /bench/preflight.sh "$URL" /bench/routes-expect.tsv |
    while IFS= read -r l; do printf 'preflight\t%s\n' "$l"; done
}

identity() {
  pause 3
  d inspect -f "$(printf 'inspect\t%s\t%s\t%s\t%s\t%s\t%s' '{{.Id}}' '{{.HostConfig.CpusetCpus}}' \
    '{{.HostConfig.Memory}}' '{{.HostConfig.NetworkMode}}' '{{.State.Pid}}' '{{.Image}}')" "$STORE_NAME"
  d exec "$PROBE" sh /probe.sh ident "$(store_cg)" "$(d inspect -f '{{.State.Pid}}' "$STORE_NAME")"
}

warmup() {
  [ "$WARMUP_SECONDS" -gt 0 ] || return 0
  d rm -f "$LOAD_NAME" >/dev/null 2>&1 || true
  oha "$WARMUP_CONNS" "$WARMUP_SECONDS" >/dev/null
  code=$(d wait "$LOAD_NAME")
  d rm "$LOAD_NAME" >/dev/null
  echo "warmup: $WARMUP_SECONDS s at $WARMUP_CONNS connections, oha exit $code" >&2
}

# One level: a JSON line (probe deltas and samples, oha's exit, the store's state), then oha's report.
level() {
  cg=$(store_cg)
  d rm -f "$LOAD_NAME" >/dev/null 2>&1 || true
  d exec "$PROBE" sh /probe.sh snap /tmp/s1 "$cg"
  id=$(oha "$1" "$SECONDS_PER")
  d exec "$PROBE" sh /probe.sh sample "$cg" "$id" &
  sampler=$!
  code=$(d wait "$LOAD_NAME")
  d exec "$PROBE" sh /probe.sh snap /tmp/s2 "$cg"
  d exec "$PROBE" touch /tmp/stop
  wait "$sampler" || true
  state=$(d inspect -f '{{.State.Pid}} {{.State.Running}} {{.State.OOMKilled}} {{.RestartCount}}' "$STORE_NAME")
  printf '{"conns":%s,"oha_exit":%s,"state":"%s","probe":%s}\n' "$1" "${code:-null}" "$state" \
    "$(d exec "$PROBE" sh /probe.sh report)"
  d logs "$LOAD_NAME"
  d rm "$LOAD_NAME" >/dev/null
}

# The store's log, then remove everything the run created.
teardown() {
  d logs "$STORE_NAME" 2>&1 | tail -n 500 || true
  d rm -f "$STORE_NAME" "$LOAD_NAME" "$PROBE" >/dev/null 2>&1 || true
  d volume rm -f "$RUN_VOL" "$BENCH_VOL" >/dev/null 2>&1 || true
}

main() { "$@"; }
MACHINE

# Run one machine step; stdout is the step's output. STEP_EXTRA_VARS names more variables to pass
# (bench/cwv.sh adds its own).
step() {
  local v
  {
    for v in DRY_RUN DOCKER STORE APP_CPUS LOAD_CPUS MEMORY IMAGE IMAGE_ID DATA_TEMPLATE OHA_IMAGE HELPER_IMAGE \
      NET_ARG EXTRA_ENV CACHE_ENV ROUTES PREFLIGHT_SH ROUTES_EXPECT READY_TIMEOUT SECONDS_PER WARMUP_SECONDS WARMUP_CONNS NOFILE \
      ${STEP_EXTRA_VARS-}; do
      printf '%s=%q\n' "$v" "${!v}"
    done
    printf '%s\n' "$MACHINE_LIB"
    printf 'main'
    printf ' %q' "$@"
    printf ' </dev/null\n'
  } | if [ "$DRY_RUN" = 1 ]; then
    echo "# $([ "$MODE" = ssh ] && echo "ssh -o BatchMode=yes $VM bash -s" || echo "bash -s"): $*" >&2
    bash -s >/dev/null
  elif [ "$MODE" = ssh ]; then
    ssh -o BatchMode=yes "$VM" bash -s
  else
    bash -s
  fi
}

# IMAGE (a tag) resolved once to its immutable ID on the machine; the store runs that ID with
# --pull=never. Keeps an IMAGE_ID already set (bench/matrix.sh resolves it once for all runs).
resolve_image() {
  if [ -z "$IMAGE_ID" ] && [ "$DRY_RUN" = 1 ]; then
    step image_id
    IMAGE_ID=sha256:dry-run-id-of-image
  elif [ -z "$IMAGE_ID" ]; then
    IMAGE_ID=$(step image_id)
  fi
  case "$IMAGE_ID" in sha256:*) ;; *) die "IMAGE $IMAGE did not resolve to an image ID (got '$IMAGE_ID')" ;; esac
}

# identity.json in directory $1 from its setup.tsv and identity.tsv; exits 3 when the store is not
# the one asked for. Application processes run one of EXES with the store's entry; helpers (HELPERS)
# are children of one of them and recorded; any other process is a problem.
identity_json() {
  local dir=$1
  cat "$dir/setup.tsv" "$dir/identity.tsv" | jq -R -s \
  --arg store "$STORE" --arg workers "$WORKERS" --arg app "$APP_CPUS" --arg load "$LOAD_CPUS" \
  --arg runtime "$RUNTIME" --argjson exes "$EXES" --argjson helpers "$HELPERS" --arg entry "$ENTRY" \
  --arg dir "$APP_DIR" --arg expect "$EXPECT_PROCS" --arg extra "$EXTRA_ENV" --argjson rep "$REP" \
  --arg image "$IMAGE" --arg image_id "$IMAGE_ID" --arg oha "$OHA_IMAGE" --arg helper "$HELPER_IMAGE" \
  --arg net "$STORE_NET" --arg memory "$MEMORY" --arg template "$DATA_TEMPLATE" --arg mode "$MODE" --arg nofile_min "$NOFILE" \
  --arg page_cache "$PAGE_CACHE" --arg cache "$CACHE" --argjson as_shipped "$AS_SHIPPED" "$JQ_CPUS"'
  (split("\n") | map(select(length > 0) | split("\t"))) as $rows
  | ($app | cpus) as $want
  | [$rows[] | select(.[0] == "proc") | {pid: (.[1] | tonumber), ppid: (.[2] | tonumber),
      threads: (.[3] | tonumber), cpus: .[4], exe: .[5], runtime: (.[5] | split("/") | last), cwd: .[6],
      cmdline: ((.[7] // "") | rtrimstr(" "))}
    | .role = (if .runtime | IN($exes[]) then "app" elif .runtime | IN($helpers[]) then "helper" else "other" end)] as $all
  | [$all[] | select(.role == "app")] as $procs
  | [$procs[].pid] as $apids
  | [$procs[] | select(.ppid | IN($apids[]) | not) | .pid] as $roots
  # The entry of one application process: go its flags; the JavaScript stores their entry in
  # their directory, relative (as the wrappers and nix/cluster.mjs get it) or absolute (a
  # node:cluster worker of either runtime runs the entry resolved against its cwd), after
  # cluster.mjs in the primary with WORKERS=2.
  | def entry_problems: . as $p | ($p.cmdline | split(" ")) as $t
      | ([$t | to_entries[] | select(.value == $entry or .value == "\($p.cwd)/\($entry)") | .key] | first) as $i
      | if $store == "go" then
          (if $t | index(["-listen"]) then empty else "pid \($p.pid) runs without -listen: \($p.cmdline)" end),
          (if $t | index(["-db", "/data/data-faster.db"]) then empty
           else "pid \($p.pid) does not run -db /data/data-faster.db: \($p.cmdline)" end)
        else
          (if $p.cwd | endswith($dir) then empty else "pid \($p.pid) runs in \($p.cwd), expected .../\($dir | ltrimstr("/"))" end),
          # Remix with PAGE_CACHE=1 runs the patched package (nix/image.nix: remix-starmaster-cached,
          # /nix/store/<hash>-remix-starmaster-cached-0-unstable/...), otherwise the demo as fetched.
          (if ($store | startswith("remix")) and ($p.cwd | contains("-remix-starmaster-cached-")) != ($page_cache == "1")
           then "pid \($p.pid) runs in \($p.cwd), expected \(if $page_cache == "1" then "" else "not " end)the cached Remix package (-remix-starmaster-cached-)"
           else empty end),
          (if $i == null then "pid \($p.pid) does not run \($entry): \($p.cmdline)" else empty end),
          (if $entry == "server.ts" and any($t[]; endswith("server-bun-native.ts"))
           then "pid \($p.pid) runs server-bun-native.ts: \($p.cmdline)" else empty end)
        end,
        (if $workers != "1" and ($p.pid | IN($roots[])) then
           (if $i != null and $i > 0 and ($t[$i - 1] | endswith("cluster.mjs")) then empty
            else "pid \($p.pid) (primary) does not run cluster.mjs before \($entry): \($p.cmdline)" end)
         elif any($t[]; endswith("cluster.mjs")) then "pid \($p.pid) runs cluster.mjs: \($p.cmdline)"
         else empty end);
    .
  | ([$rows[] | select(.[0] == "env") | .[1] | capture("^(?<k>[^=]+)=(?<v>.*)$") | {(.k): .v}] | add // {}) as $env
  | ([$rows[] | select(.[0] == "inspect")] | first // []) as $ins
  | ([$rows[] | select(.[0] == "count")] | first // []) as $count
  | [$rows[] | select(.[0] == "nofile") | {pid: (.[1] | tonumber), soft: .[2]}] as $nofile
  | ([$rows[] | select(.[0] == "route") | {(.[1]): (.[2] // "")}] | add // {}) as $routes
  | [$rows[] | select(.[0] == "preflight") | .[1]] as $preflight
  | ($extra | split("=")) as $x
  | ($procs | length) as $nrt
  | [ (if $env.STORE != $store then "STORE in the container is \($env.STORE), expected \($store)" else empty end),
      (if $env[$x[0]] != $x[1] then "\($x[0]) in the container is \($env[$x[0]]), expected \($x[1])" else empty end),
      (if $page_cache == "" and $env.PAGE_CACHE != null then "PAGE_CACHE in the container is \($env.PAGE_CACHE), expected unset (as shipped)"
       elif $page_cache != "" and $env.PAGE_CACHE != $page_cache then "PAGE_CACHE in the container is \($env.PAGE_CACHE // "unset"), expected \($page_cache)"
       else empty end),
      # Timed runs set no probe header and keep the default cache bounds (PAGE_CACHE_PROBE, _TTL_MS, _MAX).
      ($env | keys[] | select(startswith("PAGE_CACHE_")) | "\(.)=\($env[.]) is set in the container, expected unset"),
      (if ($ins[2] | cpus) != $want then "container cpuset is \($ins[2]), expected \($app)" else empty end),
      (if $ins[6] != $image_id then "container runs image \($ins[6]), expected \($image_id) (\($image))" else empty end),
      ($all[] | select((.cpus | cpus) != $want) | "pid \(.pid) (\(.runtime)) may run on vCPUs \(.cpus), expected \($app)"),
      ($all[] | select(.role == "other")
       | "pid \(.pid) runs \(.exe), expected \($exes | join(" or "))\(if $helpers == [] then "" else " or a helper (\($helpers | join(", ")))" end)"),
      ($all[] | select(.role == "helper" and (.ppid | IN($apids[]) | not))
       | "helper pid \(.pid) (\(.runtime)) is not a child of an application process"),
      ($procs[] | entry_problems),
      (if ($expect | split(" ") | index([$nrt | tostring])) == null
       then "\($nrt) \($runtime) processes, expected \($expect | split(" ") | join(" or ")) for WORKERS=\($workers)" else empty end),
      (if $nrt > 0 and ($roots | length) != 1
       then "\($roots | length) \($runtime) processes without a \($runtime) parent, expected 1" else empty end),
      (if $routes == {} then "no route statuses" else empty end),
      ($nofile[] | select(.soft != "unlimited" and ((.soft | tonumber? // 0) < ($nofile_min | tonumber)))
       | "pid \(.pid) may open only \(.soft) files, expected at least \($nofile_min)"),
      ($routes | to_entries[] | select(.value != "200") | "\(.key) answered \(.value)"),
      ($preflight[] | select(startswith("FAIL")) | "preflight: \(.)"),
      ($routes | keys[] as $r | select([$preflight[] | select(startswith("ok   \($r):"))] == [])
       | "preflight: no content check passed for \($r)")
    ] as $problems
  | {ok: ($problems == []), problems: $problems, store: $store, workers: ($workers | tonumber), rep: $rep,
     page_cache: (if $page_cache == "" then null else $page_cache end), cache: $cache, as_shipped: $as_shipped,
     app_cpus: $app, app_vcpus: ($want | length), load_cpus: $load, expected_runtime: $runtime,
     runtime_processes: $nrt, helpers: [$all[] | select(.role == "helper")],
     process_count: (($count[1] // "0") | tonumber),
     thread_count: (($count[2] // "0") | tonumber), env: $env, processes: $all, routes: $routes,
     preflight: $preflight, nofile: $nofile,
     container: {id: $ins[1], cpuset: $ins[2], memory_bytes: (($ins[3] // "0") | tonumber), network: $ins[4],
                 pid: (($ins[5] // "0") | tonumber), image_id: $ins[6]},
     params: {mode: $mode, image: $image, image_id: $image_id, oha_image: $oha, helper_image: $helper, store_net: $net,
              memory: $memory, data_template: $template, extra_env: $extra}}' > "$dir/identity.json"
  if ! jq -e .ok "$dir/identity.json" >/dev/null; then
    jq -r '.problems[] | "identity: " + .' "$dir/identity.json" >&2
    exit 3
  fi
  jq -r '"identity ok: \(.runtime_processes) \(.expected_runtime) process(es), \(.thread_count) threads, vCPUs \(.app_cpus)"' "$dir/identity.json" >&2
}

# Sourced (bench/cwv.sh): the settings, the machine library, step and identity_json, nothing run.
[ "${BASH_SOURCE[0]}" = "$0" ] || return 0

echo "== $TIER/$VARIANT r$REP: STORE=$STORE WORKERS=$WORKERS PAGE_CACHE=${PAGE_CACHE:-unset} (cache $CACHE, as shipped $AS_SHIPPED) APP_CPUS=$APP_CPUS LOAD_CPUS=$LOAD_CPUS ($MODE${VM:+ $VM})" >&2
resolve_image
if [ "$DRY_RUN" = 1 ]; then
  step setup
  step identity
  step warmup
  for c in $LOADS; do step level "$c"; done
  step teardown
  exit 0
fi

rm -rf "$DIR"
mkdir -p "$DIR"
trap 'step teardown > "$DIR/store.log" 2>/dev/null || true' EXIT
step setup > "$DIR/setup.tsv"
step identity > "$DIR/identity.tsv"
identity_json "$DIR"
step warmup
main_pid=$(jq .container.pid "$DIR/identity.json")
procs=$(jq .process_count "$DIR/identity.json")
for c in $LOADS; do
  step level "$c" > "$DIR/raw-c$c.txt"
  head -n 1 "$DIR/raw-c$c.txt" > "$DIR/probe-c$c.json"
  tail -n +2 "$DIR/raw-c$c.txt" > "$DIR/oha-c$c.json"
  rm "$DIR/raw-c$c.txt"
  oha=null
  if jq -e .summary "$DIR/oha-c$c.json" >/dev/null 2>&1; then oha=$(jq -c . "$DIR/oha-c$c.json"); fi
  # The letter's fields (same jq as bench/vm-ramp.sh) plus the new ones; cpu_cores is the
  # letter's formula summed over APP_CPUS, so it equals app_busy_cores.
  jq -c --argjson oha "$oha" --argjson app "$APP_SET" --argjson load "$LOAD_SET" \
    --argjson pid "$main_pid" --argjson procs "$procs" --arg store "$STORE" --argjson workers "$WORKERS" \
    --arg page_cache "$PAGE_CACHE" --arg cache "$CACHE" --argjson as_shipped "$AS_SHIPPED" '
    def r(n): . * n | round / n;
    def frac: if (.[0] + .[1]) > 0 then .[0] / (.[0] + .[1]) else 0 end;
    def steal: (map(.[2]) | add) as $s | (map(.[0] + .[1] + .[2]) | add) as $all
      | if $all > 0 then 100 * $s / $all else 0 end;
    .probe as $p | (.state | split(" ")) as $st
    | [$app[] | $p.cpus[tostring]] as $A | [$load[] | $p.cpus[tostring]] as $L
    | ([$A[] | frac] | add) as $abusy | ([$L[] | frac] | add) as $lbusy
    | (100 * $lbusy / ($load | length)) as $lpct | ($A | steal) as $asteal | ($L | steal) as $lsteal
    | (if $oha == null then {conns: .conns, rps: null, error_pct: null} else $oha
      | (.statusCodeDistribution // {}) as $s
      | ([$s | to_entries[] | select(.key | startswith("2")) | .value] | add // 0) as $ok
      | (([(.errorDistribution // {}) | to_entries[] | select(.key | test("deadline") | not) | .value] | add // 0)
         + ([$s | to_entries[] | select(.key | startswith("2") | not) | .value] | add // 0)) as $bad
      | {seconds: (.summary.total * 100 | round / 100), rps: ($ok / .summary.total | floor),
         error_pct: (if ($ok + $bad) > 0 then (10000 * $bad / ($ok + $bad) | round / 100) else 100 end),
         p50_ms: (.latencyPercentiles.p50 * 100000 | round / 100), p95_ms: (.latencyPercentiles.p95 * 100000 | round / 100),
         p99_ms: (.latencyPercentiles.p99 * 100000 | round / 100)} end) as $res
    | {conns: .conns} + $res + {
        cpu_cores: ($abusy | r(1000)),
        store_cgroup_cores: (if $p.t > 0 then $p.store_us / $p.t / 1e6 | r(1000) else null end),
        rss_peak_mb: ($p.anon_peak / 1048576 | round),
        store: $store, workers: $workers, app_vcpus: ($app | length),
        page_cache: (if $page_cache == "" then null else $page_cache end), cache: $cache, as_shipped: $as_shipped,
        app_busy_cores: ($abusy | r(1000)), app_busy_per_vcpu: [$A[] | frac | r(1000)],
        app_steal_pct: ($asteal | r(100)),
        load_busy_cores: ($lbusy | r(1000)), load_busy_pct: ($lpct | r(10)), load_steal_pct: ($lsteal | r(100)),
        load_cgroup_cores: (if $p.load == null or ($p.load[3] - $p.load[1]) <= 0 then null
                            else ($p.load[2] - $p.load[0]) / ($p.load[3] - $p.load[1]) / 1e6 | r(1000) end),
        store_procs: $p.procs, store_threads: $p.threads, procs_cpu: $p.procs_cpu, oha_exit: .oha_exit,
        flags: [ (if $oha == null then "oha_failed" else empty end),
                 (if $lpct > 75 then "loadgen_saturated" else empty end),
                 (if $asteal > 2 or $lsteal > 2 then "steal" else empty end),
                 (if ($st[0] | tonumber) != $pid or $st[1] != "true" or $st[2] != "false" then "store_changed" else empty end),
                 (if $p.procs != $procs then "procs_changed" else empty end) ]}' \
    "$DIR/probe-c$c.json" > "$DIR/server-c$c.json"
  echo "$VARIANT $TIER r$REP c=$c $(cat "$DIR/server-c$c.json")"
  sleep 3
done
