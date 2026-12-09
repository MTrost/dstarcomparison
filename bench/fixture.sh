#!/usr/bin/env bash
# Small catalog for local correctness checks (never for timing): the NextFaster data.zip with only
# the first N products, plus every product the five measured URLs need (the subcategory
# 3d-anatomy-models and the product canvas-zipper-tool-bag). Categories, subcategories and
# collections are kept whole, so every store seeds the same catalog from it without a product limit.
#
#   bench/fixture.sh <data.zip> <out.zip> [N=5000]
set -euo pipefail
src="$1"
out="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
n="${3:-5000}"
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
unzip -p "$src" data.sql | awk -F'\t' -v n="$n" '
  /^COPY public\.products / { inproducts = 1; print; next }
  inproducts && $0 == "\\." { inproducts = 0; print; next }
  inproducts { if (++i <= n || $5 == "3d-anatomy-models" || $1 == "canvas-zipper-tool-bag") print; next }
  { print }
' > "$dir/data.sql"
rm -f "$out"
(cd "$dir" && zip -q -X "$out" data.sql)
echo "$out: $(awk '/^COPY public\.products /{p=1;next} p&&/^\\\.$/{p=0} p{c++} END{print c}' "$dir/data.sql") products"
