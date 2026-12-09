#!/bin/sh
# Hard gate before timing: every measured URL answers 200 with the catalog content listed in
# bench/routes-expect.tsv (an empty listing or a not-found page fails, even if two stores agree).
#   bench/preflight.sh <base-url> [expect.tsv]        exit 0 = all pass, 1 = a route failed
# POSIX sh with curl or busybox wget, so it also runs inside the harness's alpine helper.
base="$1"
expect="${2:-$(dirname "$0")/routes-expect.tsv}"
body=$(mktemp)
trap 'rm -f "$body"' EXIT
fetch() {
  if command -v curl >/dev/null 2>&1; then
    curl -sS --max-time 60 -o "$body" -w '%{http_code}' "$1"
  else
    # busybox wget exits non-zero on any status other than 2xx; it follows no redirects with -Y.
    if wget -q -T 60 -O "$body" "$1"; then echo 200; else echo fail; fi
  fi
}
failed=0
last=""
while IFS="$(printf '\t')" read -r route min needle; do
  case "$route" in "#"* | "") continue ;; esac
  if [ "$route" != "$last" ]; then
    status=$(fetch "$base$route")
    last="$route"
  fi
  if [ "$status" != 200 ]; then
    echo "FAIL $route: status $status"
    failed=1
    continue
  fi
  count=$(awk -v n="$needle" '{ s = $0; while ((i = index(s, n)) > 0) { c++; s = substr(s, i + length(n)) } } END { print c + 0 }' "$body")
  if [ "$count" -ge "$min" ]; then
    echo "ok   $route: $count x $needle"
  else
    echo "FAIL $route: $count x $needle (need $min)"
    failed=1
  fi
done < "$expect"
exit "$failed"
