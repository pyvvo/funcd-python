{
  description = "funcd Python shim and examples";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    # Python on macOS, on its own pin: macOS 27 refuses to load a library in the main pin's libffi, so that pin's
    # Python aborts on `import ctypes` (NixOS/nixpkgs#541367). nixpkgs fixed it in July 2026: once the main pin is
    # newer, drop this input.
    nixpkgs-python-darwin.url = "github:NixOS/nixpkgs/c6886d43ba48ee635b6fdd0959ce725b4d72efd2"; # python 3.14.11
  };

  outputs = { self, nixpkgs, nixpkgs-python-darwin }: let
    supportedSystems = [ "aarch64-darwin" "x86_64-linux" "aarch64-linux" ];
    forAllSystems = nixpkgs.lib.genAttrs supportedSystems;
  in {
    devShells = forAllSystems (system: let
      pkgs = import nixpkgs { inherit system; };
      python = if pkgs.stdenv.isDarwin then (import nixpkgs-python-darwin { inherit system; }).python314 else pkgs.python314;
    in {
      # python 3.14 so the subinterpreter pool-host tests run instead of skipping (ADR-0050)
      default = pkgs.mkShellNoCC ({
        packages = with pkgs; [
          python
          uv
          go
          just
          git
          lefthook
          ruff
        ];
        UV_PYTHON_DOWNLOADS = "never";
        # installs the git hooks from lefthook.yml; idempotent
        shellHook = ''
          [ -d .git ] && lefthook install >/dev/null 2>&1 || true
        '';
      } // pkgs.lib.optionalAttrs pkgs.stdenv.isLinux {
        # PyPI's manylinux wheels (duckdb) link libstdc++, which Nix's python cannot find on Linux
        LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [ pkgs.stdenv.cc.cc.lib ];
      });
    });
  };
}
