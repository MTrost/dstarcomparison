// remix-bun-native (diagnostic): the Remix 3 StarMaster demo's server.ts with Bun.serve in place of
// remix/node-fetch-server, so Bun serves the same router without the node:http compatibility layer.
// Everything else is as in demos/starmaster/server.ts at 642b1b0: database setup, the router, PORT,
// and closing the asset server on shutdown (the HMR branches are development-only and left out).
// nix/remix-starmaster.nix copies this file next to server.ts as server-bun-native.ts; it does not
// run from here.
import { ensureDatabaseReady } from './app/data/setup.ts'
import { createStarMasterRouter } from './app/router.ts'
import { assets } from './app/utils/assets.ts'

await ensureDatabaseReady()

const router = createStarMasterRouter()
const port = process.env.PORT ? Number.parseInt(process.env.PORT, 10) : 44100

const server = Bun.serve({
  port,
  // Only the request: Bun passes the server as a second argument, which router.fetch would take
  // as RequestInit. node-fetch-server also calls a one-argument handler with the request alone.
  fetch: (request) => router.fetch(request),
  // node-fetch-server's default: log the error, answer with a plain 500.
  error(error) {
    console.error(error)
    return new Response('Internal Server Error', {
      status: 500,
      headers: { 'Content-Type': 'text/plain' },
    })
  },
})

console.log(`StarMaster (Remix 3) is running on http://localhost:${server.port}`)
console.log('Demo account: demo / starmaster')

let shuttingDown = false

async function shutdown() {
  if (shuttingDown) {
    await server.stop(true)
    return
  }

  shuttingDown = true

  let timeout = setTimeout(() => {
    void server.stop(true)
  }, 10_000)
  timeout.unref()

  await server.stop()
  clearTimeout(timeout)

  try {
    await assets.close()
  } catch (error) {
    console.error('Failed to close asset server:', error)
    process.exitCode = 1
  }
}

process.on('SIGINT', () => {
  void shutdown()
})
process.on('SIGTERM', () => {
  void shutdown()
})
