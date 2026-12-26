The host owns the optical scene, camera grid and experiment history. The simulator owns clock time. A fixed detector prevents alignment changes from moving the measurement origin. A +200 µm shift moves the center from 31.5 to 35.5. Abort on inconsistent measurements.

```mermaid
sequenceDiagram
 Runner->>OPOSSUM: mirror pitch
 OPOSSUM->>Camera: weighted detector hits
 Camera->>Simulator: fixed raster
 Simulator->>Runner: position and latency
```
