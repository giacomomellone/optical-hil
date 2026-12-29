# Working agreements

The host owns the optical scene, camera grid, sensor driver and experiment record. Use pinned instrument contracts. Keep board-specific wiring here.

- Read the affected specification first. Update the contract and its boundary tests together when behavior changes.
- Use names that express intent and units. Derive scales and limits. Separate calculation from I/O. Explain a trade-off or invariant once.
- Handle Rust errors and conversions explicitly. Justify unsafe code. Keep optical, camera and RTL errors separate. Never run PR code during review.
- Preserve tolerances and quality gates. Run the relevant checks from the development guide and report failures, missing tools and assumptions.
- Keep one source per contract. Add an SVG only when it clarifies a boundary, geometry or timing. Keep generated reports out of Git.
- Keep commits focused. State the problem, decision and measured evidence in the PR. Link the relevant code and tests. Leave merging to the owner.
