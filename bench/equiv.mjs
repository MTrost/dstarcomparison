// Do two servers serve the same thing? Requests each route from both, one at a time, with
// `Accept-Encoding: br, gzip` (like oha) and no cookies, then compares the status, the response
// headers and the decompressed body. Only per-request randomness is masked: nonces, cookie values,
// Remix's random hydration ids, the ETag of a body that held one of them, Date and server-timing,
// plus the live values of /analytics (LIVE below). Asset fingerprints, content and ETags are
// compared as they are. Every /assets/ URL and <link> stylesheet or icon the pages (and those
// assets) reference is fetched too, so client JS and CSS must be byte-identical. Compressed sizes
// are reported; a difference over 1% is flagged, not failed (brotli output of a streamed page
// varies by up to ~1% between two requests to the same server).
//   node bench/equiv.mjs <baseA> <baseB> [--routes=load|parity] [--allow=<pair>] [--json out.json]
//     load   = the 5 ROUTES of bench/vm-ramp.sh (default)
//     parity = the 11 ROUTES of bench/parity.mjs
//     --allow=remix~remix-bun accepts the documented differences of that pair in
//     bench/equiv-exceptions.json, as exact strings only; anything else still fails.
// Exits 1 when any route or asset differs (beyond the allowed exceptions).
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import http from "node:http";
import https from "node:https";
import { tmpdir } from "node:os";
import path from "node:path";
import zlib from "node:zlib";

const args = process.argv.slice(2);
const jsonAt = args.indexOf("--json");
const jsonOut = jsonAt >= 0 ? args[jsonAt + 1] : undefined;
const set = args.find((a) => a.startsWith("--routes="))?.slice(9) ?? "load";
const pair = args.find((a) => a.startsWith("--allow="))?.slice(8);
const [baseA, baseB] = args.filter((a, i) => !a.startsWith("--") && (jsonAt < 0 || i !== jsonAt + 1));
if (!baseB || !["load", "parity"].includes(set)) {
  console.error("usage: node bench/equiv.mjs <baseA> <baseB> [--routes=load|parity] [--json out.json]");
  process.exit(2);
}

// The route lists live in the scripts that use them; read them from there.
const bench = (f) => readFileSync(path.join(import.meta.dirname, f), "utf8");
const ROUTES =
  set === "load"
    ? bench("vm-ramp.sh").match(/^ROUTES=\(([^)]*)\)/m)[1].split(/\s+/).filter(Boolean)
    : [...bench("parity.mjs").match(/export const ROUTES = \{([^}]*)\}/)[1].matchAll(/:\s*"([^"]+)"/g)].map((m) => m[1]);

const EXCEPTIONS = pair
  ? JSON.parse(readFileSync(path.join(import.meta.dirname, "equiv-exceptions.json"), "utf8")).filter((e) => e.pairs.includes(pair))
  : [];
if (pair && EXCEPTIONS.length === 0) {
  console.error(`no exceptions for pair ${pair} in bench/equiv-exceptions.json`);
  process.exit(2);
}

// Hop-by-hop and per-request headers; everything else must match.
const IGNORED = new Set(["date", "connection", "keep-alive", "transfer-encoding", "content-length", "server-timing"]);
const TEXT = /^(text\/|application\/(json|javascript|xml|manifest\+json))|\+xml|javascript/;
// Pages that show the server's live metrics. Two consecutive requests to one server differ there
// (found by diffing them, Datastar and Remix alike) only in these places, which are masked; every
// other byte of the page, layout numbers and client code included, must match:
//   the KPI values (<div class="kpi-val">), the latency table cells (<td>number</td>), each
//   chart's latest value (in its head and its aria-label), the sparkline points, Datastar's hubs signal,
//   the list of recent viewers (a hub label and a random tab_id prefix per row), and in Remix's
//   rmx-data JSON the same metrics by key (and its viewers list). Go renders the same metrics its
//   own way: KPI values in <p class="kpi-val"> (the leading number only, so a RAM total and
//   "Unavailable" stay compared), latency cells as <td>0.50 ms</td>, each trend's latest value as
//   </svg> <span>0.50 ms</span> (unit ms, MiB or none) and the hub counts in <starmaster-globe counts="...">.
const LIVE = new Set(["/analytics"]);
const NUM = String.raw`-?\d+(?:\.\d+)?(?:e[-+]?\d+)?`;
// Rendered numbers, which the dashboards group with toLocaleString("en-US"): 1,001.
const SHOWN = String.raw`-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?`;
const LIVE_KEYS = "activeViewers|totalViews|registeredUsers|processCpuPct|hostRamUsedMb|hostRamTotalMb|hostRamPct|sseConnections|n|min|max|p50|p90|p99|p999";
const liveMask = (text) =>
  text
    .replace(/(?:<li class="analytics-viewer-row"><span>[^<]*<\/span><span class="analytics-viewer-tab">[^<]*<\/span><\/li>)+/g, "<viewers>")
    .replace(/"viewers":\[(?:\{"tabId":"[^"]*","label":"[^"]*","lat":[-\d.e]+,"lng":[-\d.e]+,"path":"[^"]*","seenAt":\d+\},?)*\]/g, '"viewers":[<viewers>]')
    .replace(new RegExp(`(<(?:div|p) class="kpi-val">)${SHOWN}`, "g"), "$1<n>")
    .replace(new RegExp(`<td>${SHOWN}( ms)?</td>`, "g"), "<td><n>$1</td>")
    .replace(new RegExp(`(</svg> <span>)${SHOWN}( (?:ms|MiB)?</span>)`, "g"), "$1<n>$2")
    .replace(/(<starmaster-globe class="analytics-globe-stage" counts=")[\d,]*"/g, '$1<n>"')
    .replace(new RegExp(`(<div class="chart-head"><span>[^<]*</span><span>)${SHOWN}`, "g"), "$1<n>")
    .replace(new RegExp(`(trend, latest )${SHOWN}`, "g"), "$1<n>")
    .replace(/(<poly(?:line|gon) points=")[-\d.,\s]*"/g, '$1<n>"')
    .replace(/(&#34;hubs&#34;:)\[[\d,]*\]/g, "$1[<n>]")
    .replace(new RegExp(`("(?:${LIVE_KEYS})":)${NUM}`, "g"), "$1<n>")
    .replace(new RegExp(`("(?:httpP50|ramPct|sseCount)":)\\[(?:${NUM},?)*\\]`, "g"), "$1[<n>]");

function get(base, p) {
  const url = new URL(p, base);
  const { request } = url.protocol === "https:" ? https : http;
  return new Promise((resolve, reject) => {
    const req = request(url, { headers: { "accept-encoding": "br, gzip" }, agent: false }, (res) => {
      const chunks = [];
      res.on("data", (c) => chunks.push(c));
      res.on("error", reject);
      res.on("end", () => {
        const raw = Buffer.concat(chunks);
        const enc = res.headers["content-encoding"];
        const body = enc === "br" ? zlib.brotliDecompressSync(raw) : enc === "gzip" ? zlib.gunzipSync(raw) : raw;
        resolve({ status: res.statusCode, headers: res.headers, size: raw.length, body });
      });
    });
    req.on("error", reject);
    req.end();
  });
}

// Per-request random values of one response, in order of appearance: nonces (CSP and attributes),
// cookie values, and Remix's random hydration/frame ids (`<!-- rmx:h:h1a2b3c4d -->`, from
// randomId() in remix/packages/component/src/server/stream.ts). Each becomes <random-N>, so the
// places one value is used (a marker and its rmx-data entry) must still line up.
function randomValues(res, text) {
  const csp = String(res.headers["content-security-policy"] ?? "");
  const cookies = [res.headers["set-cookie"] ?? []].flat();
  return [...new Set([
    ...[...csp.matchAll(/'nonce-([^']+)'/g)].map((m) => m[1]),
    ...[...text.matchAll(/\bnonce="([^"]+)"/g)].map((m) => m[1]),
    ...cookies.map((c) => c.match(/^[^=]+=([^;]*)/)?.[1]).filter((v) => v && v.length >= 8),
    ...[...text.matchAll(/<!-- rmx:[a-z]+:([a-z][0-9a-f]{8}) -->/g)].map((m) => m[1]),
  ])];
}

function normalize(res, route) {
  const type = String(res.headers["content-type"] ?? "");
  const text = TEXT.test(type) ? res.body.toString("utf8") : null;
  const values = randomValues(res, text ?? "");
  const mask = (s) => values.reduce((s, v, i) => s.replaceAll(v, `<random-${i}>`), s);
  // A page's ETag is derived from its bytes, nonce included, so it is random exactly when the body
  // held a masked value; every other ETag is compared as it is.
  const randomBody = text !== null && values.some((v) => text.includes(v));
  const headers = {};
  for (const [name, value] of Object.entries(res.headers)) {
    if (IGNORED.has(name)) continue;
    if (name === "etag" && randomBody) headers[name] = "<etag of a body with random values>";
    else if (name === "set-cookie") headers[name] = value.map((c) => c.replace(/^([^=]+)=[^;]*/, "$1=<value>")).join("\n");
    else headers[name] = mask(String(value));
  }
  const body = text === null ? res.body : LIVE.has(route) ? liveMask(mask(text)) : mask(text);
  const sha256 = createHash("sha256").update(body).digest("hex");
  return { status: res.status, headers, text: text === null ? null : body, sha256, size: res.size };
}

function compare(a, b) {
  const diffs = [];
  if (a.status !== b.status) diffs.push(`status ${a.status}/${b.status}`);
  for (const name of new Set([...Object.keys(a.headers), ...Object.keys(b.headers)]))
    if (a.headers[name] !== b.headers[name]) diffs.push(`header ${name}: ${a.headers[name] ?? "-"} | ${b.headers[name] ?? "-"}`);
  if (a.sha256 !== b.sha256) diffs.push("body");
  return diffs;
}

// Short unified diff of two bodies, one tag per line so minified HTML diffs readably.
function bodyDiff(a, b) {
  const dir = mkdtempSync(path.join(tmpdir(), "equiv-"));
  const split = (s) => (s ?? "<binary>").replace(/></g, ">\n<") + "\n";
  writeFileSync(path.join(dir, "A"), split(a.text));
  writeFileSync(path.join(dir, "B"), split(b.text));
  let out = "";
  try {
    execFileSync("diff", ["-u", "A", "B"], { cwd: dir, encoding: "utf8" });
  } catch (e) {
    out = e.stdout;
  }
  rmSync(dir, { recursive: true });
  const lines = out.split("\n");
  const short = (l) => (l.length > 300 ? `${l.slice(0, 300)}... (${l.length} chars)` : l);
  return lines.slice(0, 40).map(short).join("\n") + (lines.length > 40 ? `\n... ${lines.length - 40} more lines` : "");
}

// Static files a response references: every /assets/ URL (scripts, import map, preloads), the
// <link> hrefs (stylesheet, icon) and same-origin <script src>. Catalog images (/img/) are not compared.
const refs = (text) => [
  ...[...(text ?? "").matchAll(/\/assets\/[^"'`\s()<>\\]+/g)].map((m) => m[0]),
  ...[...(text ?? "").matchAll(/<link\b[^>]*\bhref="(\/(?!img\/)[^"]+)"/g)].map((m) => m[1]),
  ...[...(text ?? "").matchAll(/<script\b[^>]*\bsrc="(\/(?!\/)[^"]+)"/g)].map((m) => m[1]),
];
// Removes the diffs that an allowed exception explains exactly. A body exception replaces its exact
// string in B with the one in A, and only counts when the bodies are then identical; a header
// exception only counts when both responses have its status and every header diff is listed.
function explain(a, b, diffs) {
  const known = [];
  for (const e of EXCEPTIONS) {
    if (e.body && diffs.includes("body") && a.text !== null && b.text !== null) {
      const count = b.text.split(e.body.b).length - 1;
      const text = b.text.replaceAll(e.body.b, e.body.a);
      if (count > 0 && createHash("sha256").update(text).digest("hex") === a.sha256) {
        diffs = diffs.filter((d) => d !== "body");
        known.push(`${e.id} x${count}`);
      }
    }
    if (e.status && a.status === e.status && b.status === e.status) {
      const headers = diffs.filter((d) => d.startsWith("header "));
      if (headers.length > 0 && headers.every((d) => e.diffs.includes(d))) {
        diffs = diffs.filter((d) => !headers.includes(d));
        known.push(e.id);
      }
    }
  }
  return { diffs, known };
}

const results = [];
const assets = new Set();
const pct = (a, b) => (a === b ? 0 : (100 * Math.abs(a - b)) / Math.max(a, b));

async function check(kind, route) {
  const a = normalize(await get(baseA, route), route);
  const b = normalize(await get(baseB, route), route);
  const live = LIVE.has(route);
  const { diffs, known } = explain(a, b, compare(a, b));
  for (const url of [...refs(a.text), ...refs(b.text)]) assets.add(url);
  const sizeDiff = pct(a.size, b.size);
  results.push({ kind, route, ok: diffs.length === 0, live, known, diffs, statusA: a.status, statusB: b.status,
    bytesA: a.size, bytesB: b.size, sizeDiffPct: +sizeDiff.toFixed(2), sizeFlag: sizeDiff > 1,
    sha256A: a.sha256, sha256B: b.sha256, diff: diffs.includes("body") ? bodyDiff(a, b) : undefined });
}

for (const route of ROUTES) await check("route", route);
const done = new Set();
for (let next; (next = [...assets].find((u) => !done.has(u))); done.add(next)) await check("asset", next);

const row = (r) =>
  [(r.ok ? (r.live ? "LIVE" : r.known.length ? "KNOWN" : "PASS") : "FAIL").padEnd(5), `${r.statusA}`.padEnd(4), `${r.bytesA}`.padStart(8), `${r.bytesB}`.padStart(8),
   `${r.sizeDiffPct.toFixed(2)}%${r.sizeFlag ? "!" : " "}`.padStart(7), r.sha256A.slice(0, 12), r.route].join("  ");
console.log(`A ${baseA}\nB ${baseB}\nroutes: ${set}   bytes = compressed size, ! = differs by more than 1%`);
console.log(`LIVE = live metrics page, equal once its live values are masked (see LIVE in equiv.mjs)\n`);
if (pair) console.log(`KNOWN = differs only by an allowed exception of ${pair} (bench/equiv-exceptions.json)\n`);
console.log("      status  bytes A  bytes B    diff  sha256 A      path");
for (const r of results) console.log(row(r));
const knownIds = {};
for (const r of results) for (const k of r.known) knownIds[k.split(" ")[0]] = (knownIds[k.split(" ")[0]] ?? 0) + 1;
for (const [id, n] of Object.entries(knownIds)) console.log(`\nKNOWN ${id}: ${n} responses`);
for (const r of results.filter((r) => !r.ok)) {
  console.log(`\nFAIL ${r.route}\n  ${r.diffs.join("\n  ")}`);
  if (r.diff) console.log(r.diff);
}
const failed = results.filter((r) => !r.ok).length;
const flagged = results.filter((r) => r.sizeFlag).length;
console.log(`\n${results.length - failed}/${results.length} equal (${ROUTES.length} routes, ${done.size} assets), ${flagged} size flags`);
if (jsonOut) writeFileSync(jsonOut, JSON.stringify({ baseA, baseB, routes: set, results }, null, 2));
process.exit(failed ? 1 : 0);
