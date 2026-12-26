{
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { nixpkgs, ... }: {
    devShells = nixpkgs.lib.genAttrs [ "aarch64-darwin" "x86_64-linux" ] (system:
      let pkgs = import nixpkgs { inherit system; };
      in { default = pkgs.mkShell {
        packages = with pkgs; [ just uv python312 verilator yosys verible graphviz gh cargo rustc rustfmt clippy pkg-config openssl ];
        UV_PYTHON = "${pkgs.python312}/bin/python3";
      }; });
  };
}
