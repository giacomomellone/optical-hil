The host owns the optical scene, camera grid and experiment history. The simulator owns clock time. A fixed detector prevents alignment changes from moving the measurement origin. A +200 µm shift moves the center from 31.5 to 35.5. Abort on inconsistent measurements.

```mermaid
sequenceDiagram
 Runner->>OPOSSUM: mirror pitch
 OPOSSUM->>Camera: weighted detector hits
 Camera->>Simulator: fixed raster
 Simulator->>Runner: position and latency
```

## Closed loop

```mermaid
flowchart LR
 Host[OPOSSUM on host] -->|local hits| Camera
 Camera -->|bytes| Profiler
 Profiler -->|Q6.8| Integrator
 Integrator -->|signed command| Actuator
 Actuator -->|pitch| Host
```

The test wrapper owns wiring. The instrument owns accumulated command state. Each sample waits for a new frame, 14 clocks of division and one controller edge. The ideal actuator applies the entire command at the next trace. A −1 mrad offset produces +4 pixels. Half-error updates target a residual below 0.25 pixel within twelve observations. Physical safety interlocks and board timing remain outside this simulation.

Use `just feedback` for the nonlinear optical loop. Read build/feedback/loop.json for sample history. The separate dynamics model uses a linearized plant, fractional first-order actuator response, whole-sample delay, time-varying disturbances and invalid samples. It reports settling sample, overshoot and residual. Delay can introduce overshoot even when the ideal model converges monotonically.

![Feedback deployment and provided interfaces](deployment.svg)
