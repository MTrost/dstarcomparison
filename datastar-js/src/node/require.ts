// Bun's require() inside an ES module, for Node (hooks.ts gives it to app modules that call it):
// resolves like the module's own imports (tsx: "@/..." paths, directory index.ts) and returns the
// module instance import already loaded, not a second copy.
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

export function bunRequire(meta: ImportMeta): (id: string) => unknown {
  const require = createRequire(meta.url);
  return (id) => {
    const url = meta.resolve(id);
    return require(url.startsWith("file:") ? fileURLToPath(url) : id);
  };
}
