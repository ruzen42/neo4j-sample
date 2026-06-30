{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
    poetry.url = "github:nix-community/poetry2nix";
  };

  outputs = { self, nixpkgs, poetry,flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
        inherit (poetry.lib.mkPoetry2Nix { inherit pkgs; }) mkPoetryApplication;
        App = mkPoetryApplication { projectDir = ./.; };
      in
      {
        devShell = pkgs.mkShell {
          buildInputs = [
            pkgs.git
            pkgs.zlib
            pkgs.python314
            pkgs.poetry
            pkgs.python314Packages.neo4j
          ];
        };

        apps.${system}.default = {
          type = "app";
          program = "${App}/bin/main.py";
        };
      });
}

