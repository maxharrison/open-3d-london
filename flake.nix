{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
    three = {
      url = "https://registry.npmjs.org/three/-/three-0.187.0.tgz";
      flake = false;
    };
  };

  outputs = { nixpkgs, three, ... }: {
    devShells = nixpkgs.lib.genAttrs [ "aarch64-darwin" "aarch64-linux" "x86_64-linux" ] (system:
      let pkgs = nixpkgs.legacyPackages.${system};
      in {
        default = pkgs.mkShellNoCC {
          packages = with pkgs; [ curl esbuild gdal osmium-tool uv ];
          THREE = three;
        };
      });
  };
}
