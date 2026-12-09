// Does a store serve its catalog pages from its page cache (mode on) or render every request (mode
// off), and does its cache keep visitors apart? Black-box, no timing: it reads only what a response
// carries anyway.
//   node bench/cache-check.mjs <base-url> <store> <on|off> [--reps=N] [--json out.json]
//     store: go, tuned, tuned-node, remix, remix-bun or remix-bun-native
//
// Evidence of a hit or a render:
//   Datastar and Remix put per-render randomness in the body: the CSP nonce (Datastar's
//   <html data-nonce>, Remix's nonce attributes) and Remix's random hydration ids
//   (<!-- rmx:h:h1a2b3c4d -->). Equal values in two responses = one render served twice (a hit);
//   new values = a fresh render.
//   Go has no per-render randomness; the store must run with PAGE_CACHE_PROBE=1, which adds
//   X-Page-Cache: hit|render (bypass on personalized pages) to its page responses. Remix's cache
//   adds the same header; whenever a response carries it, it must agree with the body.
//
// Requests (node:http, one keep-alive connection per client, so no client shares another's
// connection; G, U and J keep a cookie jar each, like a browser):
//   anonymous    clients A and B take turns, REPS rounds over the 5 measured URLs (ROUTES of
//                bench/vm-ramp.sh) with Accept-Encoding "br, gzip", "gzip" and none; they send
//                no cookies, as oha does in the timed runs (Remix's cache serves only requests
//                without a Cookie header)
//   with cookies client J, anonymous with a cookie jar, opens each URL twice (no mode expected:
//                Datastar serves it from the cache, Remix renders it)
//   guest cart   client G opens /, puts the product of the last URL in its cart twice, then opens
//                each URL twice
//   signed in    client U signs up with a random username, then opens each URL twice
//   anonymous    client C, a new visitor after G and U, opens each URL once
// Checks:
//   status, encoding     200; Content-Encoding is one the request accepted (Go answers a gzip-only
//                        request uncompressed); the body decodes
//   evidence             every page response carries its render evidence (see above)
//   mode                 on: after the first response of each URL and encoding, hits only;
//                        off: every response rendered (no two responses share their randomness)
//   probe header         when present: on = hit after the first response, off = render; agrees
//                        with the body
//   encodings separate   responses with different Content-Encoding never carry the same bytes
//   cookies              no cookie value (8+ characters) is ever set to two clients; a request that
//                        sends cookies is never answered with another client's value
//   guest cart, signed in   the client's setup worked; its pages are rendered for it (no hit, no
//                        randomness of any other response) and show its cart count or username
//   no leak              J's and C's pages show neither G's cart nor U's username; with mode on,
//                        C still gets the shared anonymous entry
// Prints a PASS/FAIL table; exits 1 on any failure, 2 on bad arguments.
import { randomBytes } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import http from "node:http";
import https from "node:https";
import path from "node:path";
import zlib from "node:zlib";

const args = process.argv.slice(2);
const jsonAt = args.indexOf("--json");
const jsonOut = jsonAt >= 0 ? args[jsonAt + 1] : undefined;
const reps = Number(args.find((a) => a.startsWith("--reps="))?.slice(7) ?? 3);
const [base, store, mode] = args.filter((a, i) => !a.startsWith("--") && (jsonAt < 0 || i !== jsonAt + 1));
const FAMILY = { go: "go", tuned: "datastar", "tuned-node": "datastar", remix: "remix", "remix-bun": "remix", "remix-bun-native": "remix" };
const family = FAMILY[store];
if (!base || !family || !["on", "off"].includes(mode) || !(reps >= 2)) {
  console.error("usage: node bench/cache-check.mjs <base-url> <go|tuned|tuned-node|remix|remix-bun|remix-bun-native> <on|off> [--reps=N>=2] [--json out.json]");
  process.exit(2);
}

const ROUTES = readFileSync(path.join(import.meta.dirname, "vm-ramp.sh"), "utf8")
  .match(/^ROUTES=\(([^)]*)\)/m)[1].split(/\s+/).filter(Boolean);
// Accept-Encoding sent, and the Content-Encodings that answer it ("" = none). Go negotiates only br,
// zstd and identity, so it answers a gzip-only request uncompressed, from its identity entry.
const ENCODINGS = [["br, gzip", ["br", "gzip"]], ["gzip", family === "go" ? [""] : ["gzip"]], ["", [""]]];
const encName = (e) => e || "none";
// The product of the last measured URL, for the cart.
const PRODUCT = ROUTES.at(-1).split("/").at(-1);

let seq = 0;
// jar = false: the client never sends cookies (it still records those it is given).
function client(name, jar = true) {
  const agent = new (base.startsWith("https:") ? https : http).Agent({ keepAlive: true, maxSockets: 1 });
  return { name, agent, jar: jar ? new Map() : null, set: [] };
}

// One request; records the cookies the client is given and keeps its jar (if any) like a browser.
function request(c, method, p, { encoding = "br, gzip", headers = {}, body } = {}) {
  const url = new URL(p, base);
  const { request } = url.protocol === "https:" ? https : http;
  const h = { ...headers };
  if (encoding) h["accept-encoding"] = encoding;
  const sentCookie = (c.jar?.size ?? 0) > 0;
  if (sentCookie) h.cookie = [...c.jar].map(([k, v]) => `${k}=${v}`).join("; ");
  if (body !== undefined) h["content-length"] = Buffer.byteLength(body);
  return new Promise((resolve, reject) => {
    const req = request(url, { method, headers: h, agent: c.agent }, (res) => {
      const chunks = [];
      res.on("data", (x) => chunks.push(x));
      res.on("error", reject);
      res.on("end", () => {
        const raw = Buffer.concat(chunks);
        const ce = String(res.headers["content-encoding"] ?? "").toLowerCase();
        let text = null;
        let decodeError = null;
        try {
          text = (ce === "br" ? zlib.brotliDecompressSync(raw) : ce === "gzip" ? zlib.gunzipSync(raw) : raw).toString("utf8");
        } catch (e) {
          decodeError = e.message;
        }
        const cookies = [res.headers["set-cookie"] ?? []].flat().map((s) => {
          const [, k, v] = s.match(/^\s*([^=;]+)=([^;]*)/) ?? [];
          const gone = v === "" || /;\s*max-age=0\b/i.test(s) || /;\s*expires=thu, 01 jan 1970/i.test(s);
          return { name: k, value: v, gone };
        }).filter((x) => x.name);
        for (const k of cookies) {
          if (k.gone) c.jar?.delete(k.name);
          else c.jar?.set(k.name, k.value);
          if (!k.gone && k.value.length >= 8) c.set.push(k.value);
        }
        resolve({ seq: seq++, client: c.name, method, route: p, encoding, ce, status: res.statusCode,
          probe: res.headers["x-page-cache"], sentCookie, cookies, raw, text, decodeError });
      });
    });
    req.on("error", reject);
    req.end(body);
  });
}

// The per-render randomness of a page body (Datastar, Remix), or null (Go, or none found).
function renderId(r) {
  if (family === "go" || r.text === null) return null;
  const values = new Set([
    ...[...r.text.matchAll(/\bnonce="([^"]+)"/g)].map((m) => m[1]),
    ...[...r.text.matchAll(/<!-- rmx:[a-z]+:([a-z][0-9a-f]{8}) -->/g)].map((m) => m[1]),
  ]);
  return values.size ? [...values].sort().join(" ") : null;
}

const rows = [];
const check = (name, subject, problems) =>
  rows.push({ check: name, subject, ok: problems.length === 0, detail: problems.slice(0, 3).join("; ") + (problems.length > 3 ? `; +${problems.length - 3} more` : "") });
const tag = (r) => `#${r.seq} ${r.client} ${encName(r.encoding)}`;

// Anonymous rounds: A and B take turns on every URL and encoding, without cookies.
const A = client("A", false);
const B = client("B", false);
const anon = [];
for (let rep = 0; rep < reps; rep++)
  for (const route of ROUTES)
    for (const [encoding] of ENCODINGS)
      for (const c of [A, B]) anon.push(await request(c, "GET", route, { encoding }));

const seenIds = new Set(anon.map(renderId).filter(Boolean));
const anonIds = (route) => new Set(anon.filter((r) => r.route === route).map(renderId).filter(Boolean));

for (const route of ROUTES) {
  const all = anon.filter((r) => r.route === route);
  for (const [encoding, accepted] of ENCODINGS) {
    const subject = `${route} [${encName(encoding)}]`;
    const rs = all.filter((r) => r.encoding === encoding);
    check("status", subject, rs.filter((r) => r.status !== 200).map((r) => `${tag(r)}: ${r.status}`));
    check("encoding", subject, rs.flatMap((r) => [
      ...(accepted.includes(r.ce) ? [] : [`${tag(r)}: Content-Encoding "${r.ce}"`]),
      ...(r.decodeError ? [`${tag(r)}: does not decode as "${r.ce || "none"}": ${r.decodeError}`] : []),
      ...(r.text !== null && !/^\s*</.test(r.text) ? [`${tag(r)}: body is not HTML`] : []),
    ]));
    const ids = rs.map(renderId);
    if (family === "go") check("evidence", subject, rs.filter((r) => !["hit", "render"].includes(r.probe)).map((r) => `${tag(r)}: X-Page-Cache "${r.probe ?? ""}" (run the store with PAGE_CACHE_PROBE=1)`));
    else check("evidence", subject, rs.filter((r, i) => !ids[i]).map((r) => `${tag(r)}: no nonce or hydration id in the body`));
    // The mode, from the body (Datastar, Remix) and from the probe header (when present).
    const problems = [];
    if (family !== "go") {
      if (mode === "on") rs.forEach((r, i) => { if (i > 0 && ids[i] !== ids[0]) problems.push(`${tag(r)}: rendered again (new nonce), expected a hit`); });
      else rs.forEach((r, i) => { if (ids[i] && all.some((o) => o !== r && renderId(o) === ids[i])) problems.push(`${tag(r)}: shares its nonce with another response, expected a render`); });
    }
    const probed = rs.filter((r) => r.probe !== undefined);
    if (probed.length) {
      if (probed.length !== rs.length) problems.push(`X-Page-Cache on ${probed.length} of ${rs.length} responses`);
      rs.forEach((r, i) => {
        if (mode === "on" && i > 0 && r.probe !== "hit") problems.push(`${tag(r)}: X-Page-Cache "${r.probe ?? ""}", expected hit`);
        if (mode === "off" && r.probe !== "render") problems.push(`${tag(r)}: X-Page-Cache "${r.probe ?? ""}", expected render`);
      });
    }
    check(`mode ${mode}`, subject, problems);
    if (probed.length && family !== "go") {
      // A hit replays the render the previous response of this URL and encoding carried (the first
      // one may replay a render served before this check); a render is new.
      check("probe agrees with body", subject, rs.flatMap((r, i) => {
        const earlier = all.some((o) => o.seq < r.seq && renderId(o) === renderId(r));
        if (r.probe === "hit" && i > 0 && ids[i] !== ids[i - 1]) return [`${tag(r)}: X-Page-Cache hit, but its nonce differs from the previous response`];
        if (r.probe === "render" && earlier) return [`${tag(r)}: X-Page-Cache render, but its nonce was served before`];
        return [];
      }));
    }
  }
  // A cache that ignores the encoding would hand one encoding's bytes to another.
  const byCe = new Map();
  for (const r of all) {
    const key = r.raw.toString("base64");
    if (!byCe.has(key)) byCe.set(key, new Set());
    byCe.get(key).add(r.ce || "none");
  }
  check("encodings separate", route, [...byCe.values()].filter((s) => s.size > 1).map((s) => `one body sent as ${[...s].join(" and ")}`));
}

// Personalized visitors: a guest with a cart and a signed-in user.
const form = (o) => new URLSearchParams(o).toString();
const FORM = { "content-type": "application/x-www-form-urlencoded", origin: new URL(base).origin };
const SETUP = {
  datastar: {
    cart: (c) => request(c, "POST", `/api/cart/add?productSlug=${encodeURIComponent(PRODUCT)}`, { headers: { origin: FORM.origin } }),
    signup: (c, user, pass) => request(c, "POST", "/auth/signup", { headers: FORM, body: form({ username: user, password: pass }) }),
  },
  remix: {
    cart: (c) => request(c, "POST", `/api/cart/add?productSlug=${encodeURIComponent(PRODUCT)}`, { headers: { accept: "application/json", origin: FORM.origin } }),
    signup: (c, user, pass) => request(c, "POST", "/auth/signup", { headers: { ...FORM, accept: "application/json" }, body: form({ username: user, password: pass }) }),
  },
  go: {
    cart: (c) => request(c, "POST", `/cart/add/${encodeURIComponent(PRODUCT)}`),
    signup: (c, user, pass) => request(c, "POST", "/account/register", { headers: FORM, body: form({ username: user, password: pass }) }),
  },
}[family];
const CART_BADGE_2 = /class="cart-badge[^"]*"[^>]*>\s*2(?!\d)/;
const username = `cc${randomBytes(5).toString("hex")}`;

const G = client("G");
await request(G, "GET", "/");
const gSetup = [await SETUP.cart(G), await SETUP.cart(G)];
check("guest cart: setup", `add ${PRODUCT} x2`, [
  ...gSetup.filter((r) => r.status >= 400).map((r) => `${tag(r)}: ${r.method} ${r.route} answered ${r.status}`),
  ...(G.jar.size ? [] : ["no cookie after adding to the cart"]),
]);
const U = client("U");
const uSetup = await SETUP.signup(U, username, randomBytes(12).toString("hex"));
check("signed in: setup", `sign up ${username}`, [
  ...(uSetup.status >= 400 ? [`${tag(uSetup)}: ${uSetup.method} ${uSetup.route} answered ${uSetup.status}: ${(uSetup.text ?? "").slice(0, 120)}`
    + (uSetup.status === 429 ? " (sign-ups are rate-limited per address, Go allows one per 15 minutes: run against a fresh store)" : "")] : []),
  ...(U.jar.size ? [] : ["no cookie after signing up"]),
]);

const personal = [];
for (const [c, who, shows, what] of [[G, "guest cart", (t) => CART_BADGE_2.test(t), "its cart count (2)"], [U, "signed in", (t) => t.includes(username), `its username ${username}`]]) {
  const rs = [];
  for (const route of ROUTES) for (let i = 0; i < 2; i++) rs.push(await request(c, "GET", route));
  personal.push(...rs);
  for (const route of ROUTES) {
    const mine = rs.filter((r) => r.route === route);
    check(`${who}: rendered`, route, mine.flatMap((r) => [
      ...(r.status !== 200 ? [`${tag(r)}: ${r.status}`] : []),
      ...(r.probe === "hit" ? [`${tag(r)}: X-Page-Cache hit`] : []),
      ...(family !== "go" && !renderId(r) ? [`${tag(r)}: no nonce in the body`] : []),
      ...(family !== "go" && renderId(r) && (seenIds.has(renderId(r)) || personal.some((o) => o !== r && renderId(o) === renderId(r)))
        ? [`${tag(r)}: replays the randomness of another response`] : []),
    ]));
    check(`${who}: shows its data`, route, mine.filter((r) => !shows(r.text ?? "")).map((r) => `${tag(r)}: does not show ${what}`));
  }
}

// After them: J, anonymous with a cookie jar, and C, a new visitor without cookies.
const J = client("J");
const C = client("C", false);
const after = [];
for (const route of ROUTES) {
  const js = [await request(J, "GET", route), await request(J, "GET", route)];
  const r = await request(C, "GET", route);
  after.push(...js, r);
  check("no leak", route, [...js, r].flatMap((x) => [
    ...(x.status !== 200 ? [`${tag(x)}: ${x.status}`] : []),
    ...(CART_BADGE_2.test(x.text ?? "") ? [`${tag(x)}: shows G's cart count`] : []),
    ...((x.text ?? "").includes(username) ? [`${tag(x)}: shows U's username`] : []),
  ]));
  const problems = [];
  if (mode === "on") {
    if (family !== "go" && !anonIds(route).has(renderId(r))) problems.push(`${tag(r)}: new nonce, expected the shared anonymous entry`);
    if (r.probe !== undefined && r.probe !== "hit") problems.push(`${tag(r)}: X-Page-Cache "${r.probe}", expected hit`);
  } else {
    if (family !== "go" && seenIds.has(renderId(r))) problems.push(`${tag(r)}: replays an earlier nonce, expected a render`);
    if (r.probe !== undefined && r.probe !== "render") problems.push(`${tag(r)}: X-Page-Cache "${r.probe}", expected render`);
  }
  check(`after personalized: mode ${mode}`, route, problems);
}

// Cookies: no value is ever given to two clients; a request that sent cookies never gets another's.
const clients = [A, B, G, U, J, C];
const owners = new Map();
for (const c of clients) for (const v of new Set(c.set)) owners.set(v, [...(owners.get(v) ?? []), c.name]);
check("set-cookie unique per client", clients.map((c) => c.name).join(" "),
  [...owners].filter(([, o]) => o.length > 1).map(([v, o]) => `${v.slice(0, 12)}... set to ${o.join(" and ")}`));
const answers = [...anon, ...gSetup, uSetup, ...personal, ...after].filter((r) => r.sentCookie);
check("cookie request answered with own cookies", `${answers.length} requests with cookies`, answers.flatMap((r) =>
  r.cookies.filter((k) => !k.gone && (owners.get(k.value) ?? []).some((o) => o !== r.client))
    .map((k) => `${tag(r)}: got ${k.name} of ${owners.get(k.value).filter((o) => o !== r.client).join(", ")}`)));

for (const c of clients) c.agent.destroy();

const failed = rows.filter((r) => !r.ok);
console.log(`cache-check ${base} store=${store} (${family}) mode=${mode} reps=${reps}`);
console.log(`${anon.length} anonymous, ${personal.length} personalized, ${after.length} after; evidence: ${family === "go" ? "X-Page-Cache" : "body nonces and hydration ids, X-Page-Cache when present"}\n`);
const width = Math.max(...rows.map((r) => r.check.length));
for (const r of rows) console.log(`${r.ok ? "PASS" : "FAIL"}  ${r.check.padEnd(width)}  ${r.subject}${r.ok ? "" : `\n      ${r.detail}`}`);
console.log(`\n${rows.length - failed.length}/${rows.length} checks pass${failed.length ? `, ${failed.length} FAIL` : ""}`);
if (jsonOut) writeFileSync(jsonOut, JSON.stringify({ base, store, family, mode, reps, username, ok: failed.length === 0, checks: rows }, null, 2));
process.exit(failed.length ? 1 : 0);
