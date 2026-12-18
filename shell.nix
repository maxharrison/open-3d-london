let
  pkgs = import (builtins.fetchTarball {
    url = "https://github.com/NixOS/nixpkgs/archive/f13cc2263db2091fb4650f8029eb334455cbde33.tar.gz";
    sha256 = "sha256-MUOpxIfAgUwK21CCfOOVW5fUuVQZp0NF0aIqd5iCPYA=";
  }) {};
in
pkgs.mkShellNoCC {
  packages = with pkgs; [ curl gdal osmium-tool (python3.withPackages (p: [ p.rasterio p.scipy p.shapely ])) ];
  THREE = builtins.fetchTarball {
    url = "https://registry.npmjs.org/three/-/three-0.146.0.tgz";
    sha256 = "0qwjl3ybn4gyjh1m6vpsh97d3yndy2lz9mb3ri4wc0nfwikzwxay";
  };
}
