# Replay one camera sequence

The FPGA repository owns the [sensor stream](https://github.com/giacomomellone/beam-controller-fpga/blob/4f15705024f38d0780702ee2c1b8600a1e59264a/docs/interfaces/sensor.md) and [measurement output](https://github.com/giacomomellone/beam-controller-fpga/blob/4f15705024f38d0780702ee2c1b8600a1e59264a/docs/interfaces/measurement.md). The host supplies the exact recorded bytes to that revision.

| ID | Observable requirement |
| --- | --- |
| REP-01 | Reject missing, reordered or corrupted frames before accepting a report. |
| REP-02 | Require exact integer agreement and the specified completion cycle for every frame. |

For a uniform raster the optical center lies halfway between columns 31 and 32. The expected output is 31.5 × 256 = 8064 counts. For fractional positions the floor operation may introduce a small rounding error even when the RTL implementation is exact.
