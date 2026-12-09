#!/usr/bin/env bash
# Writes $OUT/meta.json once per run: the machine's CPUs (lscpu where the machine has it; model,
# MHz and thread siblings as a container sees them), kernel, Docker, the image (its tag IMAGE and
# immutable ID; IMAGE_ID when bench/matrix.sh resolved it) and the pinned helper images, the
# runtime versions inside the image, this repository's commit, the date and the mode. The image
# must be loaded on the machine; it is never pulled (only the helpers pinned by digest are).
# Same machine access as bench/ramp.sh (MODE=local, or MODE=ssh with VM=<ssh host>).
#
#   OUT=results/matrix-<date> MODE=ssh VM=bench-vm DOCKER='sudo docker' bench/meta.sh
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="${OUT:-results/matrix-$(date +%Y%m%d)}"
IMAGE="${IMAGE:-starmaster:latest}"
IMAGE_ID="${IMAGE_ID:-}"
VM="${VM:-}"
MODE="${MODE:-$([ -n "$VM" ] && echo ssh || echo local)}"
DOCKER="${DOCKER:-docker}"
OHA_IMAGE="${OHA_IMAGE:-ghcr.io/hatoo/oha:1.17.0@sha256:9e8cd7468794d692acda410de42738aa1d2fa0268a5c56d1d58581874ee2b0eb}"
HELPER_IMAGE="${HELPER_IMAGE:-alpine:3.22@sha256:49340b346798875b5592e5d420241f2f9cfba5f47e62ebb1446a1b34734e898f}"
case "$MODE" in local) ;; ssh) [ -n "$VM" ] || { echo "meta: MODE=ssh needs VM" >&2; exit 1; } ;; *) echo "meta: MODE must be local or ssh" >&2; exit 1 ;; esac

# The machine side prints "@@@ <name>" headers, each followed by that section's output.
read -r -d '' MACHINE <<'MACHINE' || true
# shellcheck disable=SC2016 # single-quoted scripts run inside containers
set -u
section() { echo "@@@ $1"; }
# shellcheck disable=SC2086 # DOCKER may be "sudo docker"
d() { $DOCKER "$@"; }
section lscpu; if command -v lscpu >/dev/null; then lscpu -J 2>/dev/null || lscpu -e; fi
section uname_machine; uname -a
section docker_version; d version --format '{{json .}}'
section docker_info
d info --format '{"server_version":{{json .ServerVersion}},"os":{{json .OperatingSystem}},"kernel":{{json .KernelVersion}},"ncpu":{{json .NCPU}},"mem_total":{{json .MemTotal}},"cgroup_driver":{{json .CgroupDriver}},"cgroup_version":{{json .CgroupVersion}},"runtime":{{json .DefaultRuntime}}}'
for img in "$OHA_IMAGE" "$HELPER_IMAGE"; do
  d image inspect "$img" >/dev/null 2>&1 || d pull -q "$img" >/dev/null
done
id=$(d image inspect --format '{{.Id}}' "${IMAGE_ID:-$IMAGE}") ||
  { echo "meta: image $IMAGE ${IMAGE_ID:+($IMAGE_ID) }is not loaded on the machine (docker load < result); it is never pulled" >&2; exit 1; }
section image; d image inspect --format '{"ref":{{json .RepoTags}},"id":{{json .Id}},"repo_digests":{{json .RepoDigests}},"created":{{json .Created}}}' "$id"
section oha_image; d image inspect --format '{"id":{{json .Id}},"repo_digests":{{json .RepoDigests}}}' "$OHA_IMAGE"
section helper_image; d image inspect --format '{"id":{{json .Id}},"repo_digests":{{json .RepoDigests}}}' "$HELPER_IMAGE"
# What a container sees of the machine's CPUs (on Docker Desktop: its Linux VM).
section container_kernel; d run --rm "$HELPER_IMAGE" uname -a
section cpu_model; d run --rm "$HELPER_IMAGE" awk -F': *' '/^model name|^Hardware|^CPU part/ && !seen[$1]++ {print $1 ": " $2}' /proc/cpuinfo
section cpu_mhz; d run --rm "$HELPER_IMAGE" awk -F': *' '/^cpu MHz/{print $2}' /proc/cpuinfo
section cpu_topology
d run --rm "$HELPER_IMAGE" sh -c 'for c in /sys/devices/system/cpu/cpu[0-9]*; do t=$c/topology
  echo "${c##*/} siblings=$(cat $t/thread_siblings_list 2>/dev/null) core=$(cat $t/core_id 2>/dev/null) package=$(cat $t/physical_package_id 2>/dev/null) governor=$(cat $c/cpufreq/scaling_governor 2>/dev/null)"; done'
# Runtimes inside the image, found in its Nix store.
section runtimes
d run --rm --pull=never --entrypoint /bin/bash "$id" -c 'shopt -s nullglob
  for b in /nix/store/*/bin/node /nix/store/*/bin/bun; do echo "${b##*/} $b $("$b" --version)"; done
  for b in /nix/store/*/bin/data-faster-go; do echo "data-faster-go $b"; done'
section go_buildinfo
if command -v go >/dev/null; then
  bin=$(d run --rm --pull=never --entrypoint /bin/bash "$id" -c 'shopt -s nullglob; set -- /nix/store/*/bin/data-faster-go; echo "${1:-}"')
  if [ -n "$bin" ]; then
    tmp=$(mktemp -d)
    cid=$(d create --pull=never "$id")
    d cp -L "$cid:$bin" "$tmp/data-faster-go" >/dev/null && go version -m "$tmp/data-faster-go"
    d rm "$cid" >/dev/null
    rm -rf "$tmp"
  fi
else
  echo "no go on the machine; see the store path under runtimes"
fi
MACHINE

mkdir -p "$OUT"
{
  printf '%s=%q\n' DOCKER "$DOCKER" IMAGE "$IMAGE" IMAGE_ID "$IMAGE_ID" OHA_IMAGE "$OHA_IMAGE" HELPER_IMAGE "$HELPER_IMAGE"
  printf '%s\n' "$MACHINE"
} | if [ "$MODE" = ssh ]; then ssh -o BatchMode=yes "$VM" bash -s; else bash -s; fi > "$OUT/meta.raw.txt.tmp"
# Sections that parse as JSON stay JSON; the others become text.
jq -R -s --arg mode "$MODE" --arg vm "$VM" --arg image "$IMAGE" --arg date "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --arg rev "$(git rev-parse HEAD)" --arg dirty "$(git status --porcelain | head -c 1)" \
  --arg controller "$(uname -a)" '
  [splits("(^|\n)@@@ ") | select(length > 0) | (index("\n") // length) as $i
   | {(.[:$i]): (.[$i + 1:] | rtrimstr("\n") | . as $text | try fromjson catch $text)}] | add
  | {date: $date, mode: $mode, vm: $vm, git_rev: $rev, git_dirty: ($dirty != ""), controller: $controller} + .
  | .image |= {tag: $image} + .' \
  "$OUT/meta.raw.txt.tmp" > "$OUT/meta.json"
rm "$OUT/meta.raw.txt.tmp"
echo "meta: $OUT/meta.json" >&2
