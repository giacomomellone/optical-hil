# Camera rasterization

A fixed grid prevents a moving beam from being recentered by per-frame normalization. The 3.2 mm square field spans 64 columns and rows. Each 50 µm bin includes its lower edge.

| ID | Observable requirement |
| --- | --- |
| CAM-01 | Discard out-of-field hits. Sum energy per bin, multiply by 12500 counts/J, round to nearest even and clip to 0–255. |
| CAM-02 | For this sampled Gaussian, keep centroid error within 0.05 pixel of the energy-weighted optical position. |
| CAM-03 | Produce identical bytes for repeated and fresh scenes and on return to nominal. |

A 0.05 pixel budget allows 2.5 µm for spatial sampling and intensity rounding. It applies to this source and grid. The output is 4096 unsigned bytes in row-major order. A dark image has no centroid.
