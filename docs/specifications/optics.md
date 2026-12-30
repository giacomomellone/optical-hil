# Fixed-detector experiment

![Side view of the folded beam and detector displacement](../diagrams/geometry.svg)

| ID | Observable requirement |
| --- | --- |
| OPT-01 | Keep the detector fixed 100 mm from the nominal 45° fold. |
| OPT-02 | Match the predicted centroid within 0.01 pixel (0.5 µm). |
| OPT-03 | Return to the nominal position and reproduce it with a fresh scene. |

A pitch change θ in radians rotates the reflected ray through 2θ. Camera columns follow detector-local y, which decreases for positive pitch. The expected column is **31.5 − 100000 tan(2θ) / 50**, with lengths in µm. A −1 mrad perturbation gives approximately 35.5.
