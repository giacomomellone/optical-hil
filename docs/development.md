# Development

Use Nix with flakes on Apple silicon macOS or x86-64 Linux. Enter `nix develop` at the repository root. Run `just setup` to check native tools and sync the locked Python environment.

Run `just check` while editing and `just ci` before review. The optional Codex Stop hook runs the fast checks once per correction. Inspect it before enabling it locally.

## Documentation

Read the Markdown directly on GitHub or run `just docs` for local search and navigation. Run `just docs-check` to check links and build the site under `build/site`. Keep source SVGs next to the pages and include text descriptions.
