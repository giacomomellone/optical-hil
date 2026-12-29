# Detector hits

`just trace` writes one CSV row per valid ray to `build/hits.csv`.

| Column | Meaning |
| --- | --- |
| scene, frame | Scene label and zero-based observation within that scene |
| mrad | Pitch offset from the nominal fold |
| x_um, y_um | Camera coordinates in µm, respectively detector-local y and x |
| joules | Energy weight of this ray |

The adapter traces a collimated 1000 nm source with 150 µm Gaussian widths and unit total energy (1 J). It samples 80 hexapolar rings within 800 µm. Normalization sets the input to the simulated camera.
