# The Remix 3 StarMaster demo (remix-run/remix PR #12513, demos/starmaster). Node runs the
# TypeScript through remix/node-tsx, so the build is an offline pnpm install of the demo's
# workspace closure. The demo keeps images under demos/starmaster/tmp; the package links that to
# /var/lib/open-letter/remix/tmp, which the service owns.
#
# patches = [ ./remix-page-cache.patch ] builds remix-starmaster-cached: the same demo with the opt-in
# page cache (PAGE_CACHE=1) added. The patch leaves the lockfile alone, so both packages install
# from the same pnpmDeps (fetched from the unpatched source). Without patches the derivation is
# exactly the as-fetched package it was before (no patches attribute at all).
{
  lib,
  stdenv,
  nodejs_24,
  pnpm_10,
  fetchPnpmDeps,
  pnpmConfigHook,
  autoPatchelfHook,
  makeWrapper,
  unzip,
  src,
  patches ? [ ],
  stateDir ? "/var/lib/open-letter/remix",
}:
stdenv.mkDerivation (finalAttrs: lib.optionalAttrs (patches != [ ]) { inherit patches; } // {
  pname = if patches == [ ] then "remix-starmaster" else "remix-starmaster-cached";
  version = "0-unstable";
  inherit src;
  pnpmWorkspaces = [ "starmaster-demo..." ];
  pnpmDeps = fetchPnpmDeps {
    pname = "remix-starmaster";
    inherit (finalAttrs) version src pnpmWorkspaces;
    pnpm = pnpm_10;
    fetcherVersion = 5;
    hash = "sha256-SbXLR2ZdWh4L97PAJAm6wr5+0pC93eNJTIxadPJobqo=";
  };
  nativeBuildInputs = [
    nodejs_24
    pnpm_10
    pnpmConfigHook
    autoPatchelfHook
    makeWrapper
  ];
  # sharp's prebuilt libvips links against libstdc++.
  buildInputs = [ stdenv.cc.cc.lib ];
  dontBuild = true;
  installPhase = ''
    app=$out/share/remix
    mkdir -p $out/share $out/bin
    cp -r . $app
    rm -rf $app/demos/starmaster/tmp $app/demos/starmaster/db/*.sqlite*
    ln -s ${stateDir}/tmp $app/demos/starmaster/tmp
    # Diagnostic entry for STORE=remix-bun-native (nix/image.nix): server.ts with Bun.serve. An added
    # file; the demo's own files stay as fetched.
    cp ${./remix-bun-native.ts} $app/demos/starmaster/server-bun-native.ts
    makeWrapper ${lib.getExe nodejs_24} $out/bin/remix-starmaster --chdir $app/demos/starmaster \
      --add-flags "--import remix/node-tsx server.ts"
    makeWrapper ${lib.getExe nodejs_24} $out/bin/remix-starmaster-seed --chdir $app/demos/starmaster \
      --add-flags "--import remix/node-tsx scripts/seed.ts" --prefix PATH : ${lib.makeBinPath [ unzip ]}
  '';
  meta.mainProgram = "remix-starmaster";
})
