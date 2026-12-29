# Development

Use Nix with flakes on Apple silicon macOS or x86-64 Linux. Enter `nix develop` at the repository root. Run `just setup` to check native tools and sync the locked Python environment.

Run `just check` while editing and `just ci` before review. The optional Codex Stop hook runs the fast checks once per correction. Inspect it before enabling it locally.

## Documentation

Read the Markdown directly on GitHub or run `just docs` for local search and navigation. Run `just docs-check` to check links and build the site under `build/site`. Keep source SVGs next to the pages and include text descriptions.

## Review a change

Run `just review https://github.com/giacomomellone/optical-hil/pull/3` from a published checkout with authenticated gh. Open the printed local URL. The page highlights changed components and links to the PR, specifications and checks. Expand either revision for its dependencies. Older branches can lack inventory data. Comparing FPGA revisions holds the current committed host revision constant.

Only run `just reproduce URL` after trusting both revisions. This runs code with host access in temporary Git worktrees. It requires sibling clones and a CI recipe on each revision.

## Instrument checkout

Replay executes the pinned instrument driver under `build/instrument`. To test local changes set RTL_DIR to an absolute path to a trusted checkout. `just synth` maps the same profiler revision.
