// Module hooks (registered by register.ts after tsx, so they run first):
// - `bun:sqlite` resolves to the node:sqlite adapter in sqlite.ts.
// - App modules that call require() get it, as Bun gives every ES module (src/lib/analytics.ts
//   requires ../db/client lazily to break an import cycle); see require.ts.
const sqlite = new URL("./sqlite.ts", import.meta.url).href;
const bunRequire = new URL("./require.ts", import.meta.url).href;
const app = new URL("../", import.meta.url).href;
const here = new URL("./", import.meta.url).href;

type Next<C, R> = (specifier: string, context: C) => Promise<R>;

export async function resolve<C>(specifier: string, context: C, next: Next<C, unknown>) {
  if (specifier === "bun:sqlite") return { url: sqlite, shortCircuit: true };
  return next(specifier, context);
}

export async function load<C>(
  url: string,
  context: C,
  next: Next<C, { format: string; source?: string | ArrayBuffer | ArrayBufferView }>,
) {
  const result = await next(url, context);
  if (
    !url.startsWith(app) ||
    url.startsWith(here) ||
    result.format !== "module" ||
    result.source == null
  )
    return result;
  const source =
    typeof result.source === "string" ? result.source : new TextDecoder().decode(result.source);
  if (!/\brequire\(/.test(source)) return result;
  // One line, prepended, so the line numbers of the module stay the same.
  const prelude = `import { bunRequire as __bunRequire } from "${bunRequire}"; const require = __bunRequire(import.meta);`;
  return { ...result, source: prelude + source };
}
