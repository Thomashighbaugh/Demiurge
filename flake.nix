{
  description = "Demiurge teaching harness: Python, Node, ffmpeg and a browser for the test suite";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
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
          browser = if pkgs.stdenv.hostPlatform.isx86_64 then pkgs.google-chrome else pkgs.chromium;
          browserPath = "${browser}/bin/${if pkgs.stdenv.hostPlatform.isx86_64 then "google-chrome" else "chromium"}";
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
            ];

            shellHook = ''
              export Demiurge_CHROME_PATH="${browserPath}"
              export NODE_PATH="${nodePlaywright pkgs}/node_modules''${NODE_PATH:+:$NODE_PATH}"
              echo "Demiurge dev shell"
              echo "  python  $(python3 -V 2>&1 | cut -d' ' -f2)"
              echo "  ffmpeg  $(ffmpeg -version | head -1 | cut -d' ' -f3)"
              echo "  node    $(node -v)"
              echo "  chrome  $Demiurge_CHROME_PATH"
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
