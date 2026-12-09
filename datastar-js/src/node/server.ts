// Node entry: serves the same app src/index.ts hands to Bun (`export default { port, idleTimeout,
// fetch }`), with @hono/node-server. Run with register.ts: `node --import ./src/node/register.ts
// src/node/server.ts`.
import type { Server } from "node:http";
import { serve } from "@hono/node-server";
import app from "../index";

/** What Bun sends for a string body without a Content-Type. */
const BUN_TEXT = "text/plain;charset=utf-8";
const textDefault = new WeakSet<Response>();
function sent(res: Response): Response {
  if (textDefault.has(res) && !res.headers.has("Content-Type"))
    res.headers.set("Content-Type", BUN_TEXT);
  return res;
}

const server = serve({
  port: app.port,
  fetch: (req, env) => {
    const res = app.fetch(req, {
      // Bun's server.timeout(req, seconds): the analytics stream turns it off for its connection.
      timeout: (_req: Request, seconds: number) => env.incoming.socket.setTimeout(seconds * 1000),
    });
    return res instanceof Promise ? res.then(sent) : sent(res);
  },
}) as Server;

// Bun's idleTimeout closes a connection idle that long, between requests or within one.
server.timeout = app.idleTimeout * 1000;
server.keepAliveTimeout = app.idleTimeout * 1000;

// serve() made @hono/node-server's Response the global one. Two of its behaviours differ from Bun's
// where the app can see them:
// - A string body without a Content-Type gets text/plain in response.headers; on Bun it has none
//   until sent, so the compress middleware (src/lib/compress.ts) leaves it alone.
// - Response.redirect throws on a relative URL; Bun uses it as the Location (src/lib/images.ts
//   redirects a missing image to /placeholder.svg).
const NodeResponse = globalThis.Response;

class BunResponse extends NodeResponse {
  constructor(body?: BodyInit | null, init?: ResponseInit) {
    super(body, init);
    if (typeof body === "string" && !new Headers(init?.headers).has("Content-Type")) {
      this.headers.delete("Content-Type");
      textDefault.add(this);
    }
  }

  static override redirect(url: string | URL, status = 302): Response {
    if (URL.canParse(url)) return NodeResponse.redirect(url, status);
    return new BunResponse(null, { status, headers: { Location: String(url) } });
  }
}

Object.defineProperty(globalThis, "Response", { value: BunResponse });
