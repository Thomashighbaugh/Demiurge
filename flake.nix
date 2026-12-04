{
  description = "Demiurge teaching harness: Python, Node, ffmpeg and a browser for the test suite";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    llm-agents.url = "github:numtide/llm-agents.nix";
  };

  nixConfig = {
    extra-substituters = [ "https://cache.numtide.com" ];
    extra-trusted-public-keys = [
      "niks3.numtide.com-1:DTx8wZduET09hRmMtKdQDxNNthLQETkc/yaX7M4qK0g="
    ];
  };

  outputs =
    { self, nixpkgs, llm-agents }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];

      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f (import nixpkgs {
        inherit system;
        config.allowUnfree = true;
      }));

      # The tests load `playwright`, but nixpkgs ships the driver as
      # `playwright-core`. This alias re-exports it under the expected name.
      nodePlaywright = pkgs: pkgs.runCommand "node-playwright-alias" { } ''
        mkdir -p $out/node_modules/playwright
        cat > $out/node_modules/playwright/package.json <<'EOF'
        { "name": "playwright", "version": "0", "main": "index.js" }
        EOF
        cat > $out/node_modules/playwright/index.js <<EOF
        module.exports = require('${pkgs.playwright-driver}/index.js');
        EOF
      '';
    in
    {
      devShells = forAllSystems (
        pkgs:
        let
          system = pkgs.stdenv.hostPlatform.system;
          browser = if pkgs.stdenv.hostPlatform.isx86_64 then pkgs.google-chrome else pkgs.chromium;
          browserPath = "${browser}/bin/${if pkgs.stdenv.hostPlatform.isx86_64 then "google-chrome" else "chromium"}";
          opencode2 = llm-agents.packages.${system}.opencode2 or null;
        in
        {
          default = pkgs.mkShell {
            packages = [
              (pkgs.python3.withPackages (ps: [
                ps.playwright
                ps.reportlab
                ps.pypdf
                ps.matplotlib
                ps."markdown-it-py"
                ps.pillow
              ]))
              pkgs.ffmpeg
              pkgs.nodejs
              browser
              pkgs.git
            ] ++ nixpkgs.lib.optional (opencode2 != null) opencode2;

            shellHook = ''
              export Demiurge_CHROME_PATH="${browserPath}"
              export NODE_PATH="${nodePlaywright pkgs}/node_modules''${NODE_PATH:+:$NODE_PATH}"
              echo "Demiurge dev shell"
              echo "  python  $(python3 -V 2>&1 | cut -d' ' -f2)"
              echo "  ffmpeg  $(ffmpeg -version | head -1 | cut -d' ' -f3)"
              echo "  node    $(node -v)"
              echo "  chrome  $Demiurge_CHROME_PATH"
              ${nixpkgs.lib.optionalString (opencode2 != null) ''
                echo "  opencode2 $(opencode2 --version 2>/dev/null | head -1)"
              ''}
              # Interactive shells hand off to the login shell instead of staying in bash.
              case "$-" in *i*) demiurge_interactive=1 ;; *) demiurge_interactive=0 ;; esac
              if [ "$demiurge_interactive" = 1 ] && [ -z "''${DEMIURGE_SHELL_EXEC:-}" ]; then
                target="''${SHELL:-}"
                # nix exports SHELL as the bash it started; prefer the real login shell.
                if [ -z "$target" ] || [ "$(basename "$target")" = "bash" ]; then
                  login="$(getent passwd "''${USER:-}" 2>/dev/null | cut -d: -f7)"
                  [ -n "$login" ] && target="$login"
                fi
                if [ -n "$target" ] && [ -x "$target" ] && [ "$(basename "$target")" != "$(basename "$0")" ]; then
                  export DEMIURGE_SHELL_EXEC=1
                  exec "$target"
                fi
              fi
            '';
          };
        }
      );

      formatter = forAllSystems (pkgs: pkgs.nixfmt-rfc-style);

      checks = forAllSystems (
        pkgs:
        let
          python = pkgs.python3.withPackages (ps: [
            ps.playwright
            ps.reportlab
            ps.pypdf
            ps.matplotlib
            ps."markdown-it-py"
            ps.pillow
          ]);
        in
        {
          suite = pkgs.runCommand "demiurge-suite" {
            nativeBuildInputs = [ python pkgs.ffmpeg pkgs.tzdata pkgs.git ];
          } ''
            cp -r ${self} source
            chmod -R u+w source
            cd source
            export Demiurge_SKIP_BROWSER=1
            export TZDIR=${pkgs.tzdata}/share/zoneinfo
            python -m unittest discover -s tests
            python skills/learning-orchestrator/scripts/validate_harness.py
            touch $out
          '';
        }
      );
    };
}
