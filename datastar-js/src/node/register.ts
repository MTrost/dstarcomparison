// Runs the Bun app on Node: `node --import ./src/node/register.ts src/node/server.ts`.
// - tsx compiles the TypeScript and TSX the way Bun does from tsconfig.json (Kita JSX, "@/..." paths).
// - hooks.ts resolves `bun:sqlite` to the node:sqlite adapter in sqlite.ts.
// - bun.ts installs the Bun APIs the app and @kitajs/html use, before any of them load.
// Worker threads inherit this flag (execArgv), so the WAL checkpoint worker gets the same setup.
import { register } from "node:module";
import { register as registerTsx } from "tsx/esm/api";

registerTsx();
register("./hooks.ts", import.meta.url);
await import("./bun");
