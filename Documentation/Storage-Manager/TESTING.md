# Testing

The host test executable covers six groups: device registration and I/O bounds; MBR validation; GPT CRC, bounds and overlap handling; filesystem-driver and VFS mount lifecycle/error propagation; concurrent block I/O; and re-entrant registry inspection from a filesystem probe.

## Reproduction

Run the Debug and Release commands in `Build-Logs/commands.txt`. The supplied archive reports an ASan/UBSan pass, but that result could not be independently reproduced in the review container: its injected `LD_PRELOAD` allocator conflicts with ASan startup, and the container could not reserve ASan shadow memory after removing the preload. Do not treat that environment failure as a product test failure or as a passing sanitizer result.

Independent review on 2026-12-22:
- Debug CMake build and CTest: passed (1/1).
- Release CMake build and CTest: passed (1/1).
- GCC `-fanalyzer` with `-Wall -Wextra -Wpedantic -Werror`: passed with no diagnostics.
- ASan/UBSan: not independently verified in this container (runtime environment limitation).

No kernel target, QEMU, emulator boot, or physical hardware test was run. Host tests are not target evidence.
