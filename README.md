# Optical hardware-in-the-loop simulation

Test beam alignment without a physical optical bench. OPOSSUM traces the reflected beam onto a stationary detector. A virtual camera feeds the same bytes to a numerical reference and the simulated FPGA.

![System boundaries and data flow](docs/diagrams/system.svg)

A **+1 mrad** mirror rotation moves the spot about 200 µm toward smaller column numbers. At 50 µm per pixel, the centroid moves from 31.5 to about 27.5.

Replay compares recorded camera images against simulated RTL. Physical operation is unverified.

[Architecture](docs/index.md) · [Specifications](docs/specifications/optics.md) · [Verification](docs/verification.md)

## Get started

```sh
nix develop
just setup
just integration
```

[Development guide](docs/development.md)
