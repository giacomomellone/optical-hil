# Optical hardware-in-the-loop simulation

![System context](diagrams/system.svg)

The host owns the optical scene, camera grid, sensor driver and experiment record. Use pinned instrument contracts. Keep board-specific wiring here.

A detector attached to the outgoing ray could follow the beam and conceal misalignment. Holding its pose fixed makes the displacement measurable. Keeping the sensor driver in the host lets us replay an identical raster when the RTL changes.

Start with [optical geometry](specifications/optics.md).

See [how to verify the design](verification.md).

[Development and local documentation](development.md)

[Fixed camera grid](specifications/camera.md)

[Replay and instrument interfaces](specifications/replay.md)

[Feedback and actuator assumptions](specifications/feedback.md)
