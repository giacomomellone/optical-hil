# Verification

Use the same 0, +1, −1, 0 mrad sequence on reused and fresh scenes. Check the optical displacement against geometry first. Then measure sensor quantization and compare the RTL with the integer result for the exact bytes it received. Keep the three errors separate so a failure identifies the responsible stage.

## Optical trace

Run `just trace`. Inspect the [hit records](interfaces/hits.md) for two successive runs of the pitch sequence and one independent scene per angle. The detector stays at its absolute pose as the mirror moves.

## Camera

Run `just experiment`. The checks in `tools/camera.py` compare the pitch sequence against OPT-01 through OPT-03 and CAM-01 through CAM-03. Inspect `build/camera.json` and the four numbered .raw frames. The camera unit tests cover clipping, pitch sign and malformed scene labels.

## Replay

Run `just integration`. Inspect `build/report.json` for the revisions, tool versions, frame hashes and separate camera, rounding and RTL errors. `verification/test_replay.py` injects mismatched frames, altered bytes, wrong counts and late measurements.

## Feedback

Run `just feedback` for twelve independent optical traces driven by the previous RTL command. Compare `build/feedback/loop.json` against `build/feedback/metrics.json`. Check the signed trajectory as well as the final value. A single crossing of the target does not establish settling.
