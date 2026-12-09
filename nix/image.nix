# One container image with all three storefronts; STORE picks which one runs:
#
#   STORE=go      Datastar, Go
#   STORE=tuned   Datastar, Bun
#   STORE=tuned-node         Datastar, the same app run by Node (seeded by Bun, like tuned)
#   STORE=remix   Remix 3, Node
#   STORE=remix-bun          Remix 3 unchanged, run by Bun (server.ts through node:http)
#   STORE=remix-bun-native   Remix 3 served by Bun.serve (diagnostic, nix/remix-bun-native.ts)
#
# WORKERS=2 runs tuned, tuned-node, remix and remix-bun as two worker processes: the same runtime,
# flags and entry, started by nix/cluster.mjs. WORKERS=1 (the default) runs them as before, one
# process. remix-bun-native ignores WORKERS; go refuses WORKERS=2 (it uses every CPU it gets).
#
# PAGE_CACHE=1 runs remix, remix-bun and remix-bun-native from remix-starmaster-cached, the demo
# with nix/remix-page-cache.patch (an opt-in rendered-page cache); unset or 0 runs the demo as
# fetched, as before. Both are seeded by the as-fetched package (same database).
#
# State lives on a volume at /data. The entrypoint does what the NixOS module's service does:
# download the NextFaster data.zip once, seed the store's SQLite database once, then become the
# server on :8080.
#
#   nix build .#image      (docker-archive tarball; docker load < result)
{
  pkgs,
  lib,
  packages,
  remix-src,
}:
let
  state = "/data";
  zip = "${state}/data.zip";
  port = "8080";

  # The Remix demo keeps sessions and images in demos/starmaster/tmp; this build links it to /data.
  remix = pkgs.callPackage ./remix-starmaster.nix {
    src = remix-src;
    stateDir = state;
  };
  remixCached = pkgs.callPackage ./remix-starmaster.nix {
    src = remix-src;
    patches = [ ./remix-page-cache.patch ];
    stateDir = state;
  };
  go = lib.getExe packages.data-faster-go;
  bun = lib.getExe pkgs.bun;
  node = lib.getExe pkgs.nodejs_24;
  cluster = ./cluster.mjs;
  # Where the tuned and Remix wrappers chdir to (nix/starmaster-tuned*.nix, nix/remix-starmaster.nix).
  tunedDir = "${packages.starmaster-tuned}/share/starmaster-tuned";
  remixDir = "${remix}/share/remix/demos/starmaster";
  remixCachedDir = "${remixCached}/share/remix/demos/starmaster";

  entry = pkgs.writeShellScript "storefront" ''
    set -eu
    export PATH=${lib.makeBinPath [ pkgs.coreutils pkgs.curl pkgs.bash ]}
    workers=''${WORKERS:-1}
    case "$workers" in 1 | 2) ;; *) echo "set WORKERS to 1 or 2" >&2; exit 64 ;; esac
    case "''${STORE:-}" in
      go)
        [ "$workers" = 1 ] || { echo "WORKERS=2 is for the JavaScript stores; go uses every CPU it gets" >&2; exit 64; }
        db=${state}/data-faster.db
        seed() { ${go} -db "$db" -seed ${zip}; }
        start() { exec ${go} -db "$db" -listen 0.0.0.0:${port}; }
        ;;
      tuned | tuned-node)
        # Same package, seed (by Bun) and database for both; only the runtime differs.
        db=${state}/starmaster.db
        export DATA_DIR=${state} DATABASE_PATH="$db" ORIGINALS_DIR=${state}/originals \
          IMAGE_CACHE_DIR=${state}/img-cache WARM_IMAGE_CACHE_ON_BOOT=false WARM_IMAGE_CACHE=false
        seed() { ${lib.getExe' packages.starmaster-tuned "starmaster-tuned-seed"}; }
        if [ "$STORE" = tuned ]; then server=${lib.getExe packages.starmaster-tuned}; else server=${lib.getExe packages.starmaster-tuned-node}; fi
        start() { exec "$server"; }
        if [ "$workers" = 2 ] && [ "$STORE" = tuned ]; then
          start() { cd ${tunedDir} && exec ${bun} ${cluster} src/index.ts; }
        elif [ "$workers" = 2 ]; then
          start() { cd ${tunedDir} && exec ${node} --import ./src/node/register.ts ${cluster} src/node/server.ts; }
        fi
        ;;
      remix)
        db=${state}/starmaster.sqlite
        export DATABASE_PATH="$db"
        mkdir -p ${state}/tmp
        seed() { ${lib.getExe' remix "remix-starmaster-seed"}; }
        if [ "''${PAGE_CACHE:-}" = 1 ]; then
          server=${lib.getExe remixCached} dir=${remixCachedDir}
        else
          server=${lib.getExe remix} dir=${remixDir}
        fi
        start() { exec "$server"; }
        if [ "$workers" = 2 ]; then
          start() { cd "$dir" && exec ${node} --import remix/node-tsx ${cluster} server.ts; }
        fi
        ;;
      remix-bun | remix-bun-native)
        # Same package, seed (by Node) and database as remix; only the runtime and entry differ.
        db=${state}/starmaster.sqlite
        export DATABASE_PATH="$db"
        mkdir -p ${state}/tmp
        seed() { ${lib.getExe' remix "remix-starmaster-seed"}; }
        if [ "$STORE" = remix-bun ]; then main=server.ts; else main=server-bun-native.ts; fi
        if [ "''${PAGE_CACHE:-}" = 1 ]; then dir=${remixCachedDir}; else dir=${remixDir}; fi
        start() { cd "$dir" && exec ${lib.getExe pkgs.bun} "$main"; }
        if [ "$workers" = 2 ] && [ "$STORE" = remix-bun ]; then
          start() { cd "$dir" && exec ${bun} ${cluster} server.ts; }
        fi
        ;;
      *)
        echo "set STORE to go, tuned, tuned-node, remix, remix-bun or remix-bun-native" >&2
        exit 64
        ;;
    esac

    mkdir -p ${state}
    if [ ! -s ${zip} ]; then
      curl -fL --retry 3 -o ${zip}.part \
        https://media.githubusercontent.com/media/ethanniser/NextFaster/main/data/data.zip
      mv ${zip}.part ${zip}
    fi
    # The marker is written only after a seed succeeds; an interrupted seed starts again.
    if [ ! -e "$db.seeded" ]; then
      rm -f "$db" "$db-wal" "$db-shm"
      seed
      touch "$db.seeded"
    fi
    start
  '';
in
{
  image = pkgs.dockerTools.buildLayeredImage {
    name = "starmaster";
    tag = "latest";
    contents = [
      pkgs.bash
      pkgs.coreutils
      pkgs.curl
      pkgs.cacert
      pkgs.dockerTools.fakeNss
    ];
    extraCommands = "mkdir -p tmp && chmod 1777 tmp";
    config = {
      Entrypoint = [ "${entry}" ];
      ExposedPorts."${port}/tcp" = { };
      Env = [
        "PORT=${port}"
        "NODE_ENV=production"
        "SEED_ZIP_PATH=${zip}"
        "SSL_CERT_FILE=${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt"
      ];
    };
  };
}
