# Separate instrument and test platform

A common bitstream could couple sensor timing to a specific board. Keep the synchronous instrument portable. The HIL host pins the instrument revision and owns transport, board wrappers and replay. Interface changes require coordinated verification.
