// WORKERS=N for the JavaScript stores (nix/image.nix): `<runtime> [loader flags] cluster.mjs <entry>`
// forks N workers with node:cluster, each running <entry> exactly as the single-process store runs
// it (the same runtime, the loader flags through execArgv, the entry as the main module, so Bun's
// default-export server still starts). This process only supervises; it never imports the app.
//
// How connections reach the workers is each runtime's default:
// - Node: the primary accepts every connection and hands it to the workers in turn
//   (cluster.SCHED_RR, Node's default everywhere but Windows).
// - Bun: each worker listens on its own socket with SO_REUSEPORT (node:http and Bun.serve both do
//   this in a cluster worker), so the kernel spreads connections: on Linux, by a hash of the
//   connection; macOS does not balance them.
//
// Workers start one after another: the next one is forked once the previous one accepts
// connections on PORT. Both apps open their SQLite database in WAL mode at startup, and a second
// process opening it at the same moment fails with SQLITE_BUSY ("database is locked") before the
// app has set busy_timeout.
//
// Nothing is restarted: when a worker exits, this process exits non-zero and the harness sees it.
import cluster from "node:cluster";
import { connect } from "node:net";
import { resolve } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";

const entry = process.argv[2];
const workers = Number(process.env.WORKERS ?? 1);
const port = Number(process.env.PORT);
if (!entry || !Number.isInteger(workers) || workers < 1 || !Number.isInteger(port)) {
  console.error("usage: WORKERS=<n> PORT=<port> <runtime> [flags] cluster.mjs <entry>");
  process.exit(64);
}

cluster.on("exit", (worker, code, signal) => {
  console.error(`cluster: worker ${worker.process.pid} exited (${signal ?? code}), stopping`);
  for (const w of Object.values(cluster.workers ?? {})) w?.process.kill();
  process.exit(1);
});

const accepts = () =>
  new Promise((done) => {
    const socket = connect(port, "127.0.0.1");
    socket.once("connect", () => {
      socket.destroy();
      done(true);
    });
    socket.once("error", () => done(false));
  });

cluster.setupPrimary({ exec: resolve(entry), args: process.argv.slice(3) });
for (let i = 0; i < workers; i++) {
  cluster.fork();
  if (i < workers - 1) while (!(await accepts())) await sleep(100);
}
