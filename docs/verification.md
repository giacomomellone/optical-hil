# Verification

Use the same 0, +1, −1, 0 mrad sequence on reused and fresh scenes. Check the optical displacement against geometry first. Then measure sensor quantization and compare the RTL with the integer result for the exact bytes it received. Keep the three errors separate so a failure identifies the responsible stage.

## Optical trace

Run `just trace`. Inspect the [hit records](interfaces/hits.md) for two successive runs of the pitch sequence and one independent scene per angle. The detector stays at its absolute pose as the mirror moves.
