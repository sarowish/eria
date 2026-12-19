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

      image = eachSystem (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python3.withPackages (ps: [
            ps.uharfbuzz
            ps.fonttools
          ]);
        in
        pkgs.runCommand "eria.svg" { } ''
          ${python}/bin/python ${./generate.py} \
            ${pkgs.jetbrains-mono}/share/fonts/truetype/JetBrainsMono-Medium.ttf \
            ${pkgs.inter}/share/fonts/truetype/InterVariable.ttf > "$out"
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
          update-image = {
            type = "app";
            meta.description = "Regenerate eria.svg in the current directory";
            program = toString (
              pkgs.writeShellScript "update-image" ''
                exec ${pkgs.coreutils}/bin/install -m 644 -T ${image.${system}} eria.svg
              ''
            );
          };
        }
      );

      checks = eachSystem (system: {
        image = nixpkgs.legacyPackages.${system}.runCommand "check-eria-image" { } ''
          if ! cmp ${./eria.svg} ${image.${system}}; then
            echo 'Run nix run .#update-image to refresh eria.svg' >&2
            exit 1
          fi
          touch "$out"
        '';
      });
    };
}
