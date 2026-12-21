let
  pkgs = import (builtins.fetchTarball {
    url = "https://github.com/NixOS/nixpkgs/archive/f13cc2263db2091fb4650f8029eb334455cbde33.tar.gz";
    sha256 = "sha256-MUOpxIfAgUwK21CCfOOVW5fUuVQZp0NF0aIqd5iCPYA=";
  }) {};
in
pkgs.mkShellNoCC {
  packages = with pkgs; [ curl esbuild gdal osmium-tool uv ];
  THREE = builtins.fetchTarball {
    url = "https://registry.npmjs.org/three/-/three-0.187.0.tgz";
    sha256 = "0l8wjm426wys9czvypj5q7fcgapcfp7a7n71a96j1k921msnamqw";
  };
}
