# The tuned Datastar build run by Node instead of Bun: the same tree and node_modules as
# starmaster-tuned (nix/starmaster-tuned.nix), so the runtime is the only difference.
# datastar-js/src/node/ supplies what Bun provides (bun:sqlite on node:sqlite, the Bun APIs the app
# calls, tsx for the TypeScript and TSX); src/node/server.ts serves the app with @hono/node-server.
# The database is seeded by Bun (starmaster-tuned-seed), as for starmaster-tuned.
{
  lib,
  stdenvNoCC,
  nodejs_24,
  makeWrapper,
  starmaster-tuned,
}:
stdenvNoCC.mkDerivation {
  pname = "starmaster-tuned-node";
  version = "0-unstable";
  dontUnpack = true;
  nativeBuildInputs = [ makeWrapper ];
  installPhase = ''
    mkdir -p $out/bin
    makeWrapper ${lib.getExe nodejs_24} $out/bin/starmaster-tuned-node \
      --chdir ${starmaster-tuned}/share/starmaster-tuned \
      --add-flags "--import ./src/node/register.ts src/node/server.ts"
  '';
  meta.mainProgram = "starmaster-tuned-node";
}
