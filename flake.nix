{
  description = "Eria keyboard layout";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      eachSystem = nixpkgs.lib.genAttrs [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
      ];

      outputFiles = [
        "eria.svg"
        "xkb/symbols/eria"
      ];

      generated = eachSystem (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python3.withPackages (ps: [
            ps.uharfbuzz
            ps.fonttools
          ]);
        in
        pkgs.runCommand "eria" { } ''
          cp ${./layout.py} layout.py
          cp ${./svg.py} svg.py
          cp ${./xkb.py} xkb.py

          mkdir -p "$out/xkb/symbols"
          ${python}/bin/python svg.py \
            ${pkgs.jetbrains-mono}/share/fonts/truetype/JetBrainsMono-Medium.ttf \
            ${pkgs.inter}/share/fonts/truetype/InterVariable.ttf > "$out/eria.svg"
          ${pkgs.python3}/bin/python xkb.py > "$out/xkb/symbols/eria"
        ''
      );
    in
    {
      apps = eachSystem (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          generate = {
            type = "app";
            meta.description = "Regenerate the Eria keyboard diagram and XKB symbols";
            program = toString (
              pkgs.writeShellScript "generate" ''
                set -eu
                for file in ${toString outputFiles}; do
                  ${pkgs.coreutils}/bin/install -Dm644 -T "${generated.${system}}/$file" "$file"
                done
              ''
            );
          };
        }
      );

      checks = eachSystem (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          generated = pkgs.runCommand "check-eria-generated" { } ''
            for file in ${toString outputFiles}; do
              if ! cmp "${./.}/$file" "${generated.${system}}/$file"; then
                echo "Run nix run .#generate to refresh $file" >&2
                exit 1
              fi
            done
            touch "$out"
          '';

          xkb = pkgs.runCommand "check-eria-xkb" { } ''
            ${pkgs.libxkbcommon}/bin/xkbcli compile-keymap \
              --include ${./xkb} --include-defaults --layout eria --test
            touch "$out"
          '';
        }
      );
    };
}
