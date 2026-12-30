# Closing the loop

A constant −1 mrad disturbance produces an initial error of about +4 pixels. A half-error controller requests +2 pixels of correction, which the ideal actuator converts into +0.5 mrad. The next trace therefore starts near −0.5 mrad. The loop advances one observation at a time with no communication delay.

| ID | Observable requirement |
| --- | --- |
| LOOP-01 | Supply the simulated [steering command](https://github.com/giacomomellone/beam-controller-fpga/blob/e35d807ff9511ea64728b0f4be7fde69054b5c00/docs/interfaces/command.md) to the next trace. Check every centroid and correction before proceeding. |
| LOOP-02 | Reduce the absolute optical error below 0.25 pixel within twelve observations of the initial four-pixel step. |

Settling is the first observation after which all remaining samples stay inside the band. Overshoot is the largest excursion past the target. Residual error is the signed final displacement.

The separate linear model in `tools/dynamics.py` explores first-order response, whole-sample delay, disturbances and invalid samples. It approximates the optical geometry and does not establish physical actuator stability.
