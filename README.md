# optical-hil
Optical simulation and hardware-in-the-loop verification for beam control systems

## Development

Enter `nix develop`, run `just setup`, then `just ci`. Use `just check` during development. See [architecture](ARCHITECTURE.md), [contracts](INTERFACES.md) and [verification](VERIFICATION.md).

Run `just review https://github.com/giacomomellone/optical-hil/pull/2` and open the printed file URL. Red shows old contracts and green shows new ones. FPGA comparisons hold the local committed host revision constant. Older revisions may lack inventories. Only use `just reproduce URL` after trusting both revisions. It executes code with host access in temporary worktrees and requires sibling clones.
