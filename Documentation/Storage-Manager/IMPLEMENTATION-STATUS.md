# Implementation status

| Area | Status | Evidence / boundary |
|---|---|---|
| Device registry | IMPLEMENTED / HOST-TESTED | Stable slot IDs, duplicate-name rejection, active-operation pinning, removal returns busy while I/O is active |
| Block I/O | IMPLEMENTED / HOST-TESTED | Capacity, overflow, exact buffer size, read-only enforcement, serialized device calls |
| MBR | IMPLEMENTED / HOST-TESTED | Signature, entry shape, bounds and overlap checks |
| GPT | IMPLEMENTED / HOST-TESTED | Header/entry CRC32, bounds, entry shape, overlap checks; no backup-header recovery |
| Filesystem driver registry | IMPLEMENTED / HOST-TESTED | Explicit driver registration and confidence probe |
| Mount coordination | IMPLEMENTED / HOST-TESTED | VFS adapter must confirm mount before ESM records it; errors propagate |
| Partition-relative I/O | IMPLEMENTED / HOST-TESTED | Partition boundary checked before forwarding |
| Physical block backend | NOT IMPLEMENTED | No hardware backend or controller integration |
| Filesystem format driver | NOT IMPLEMENTED | No on-disk filesystem format is supported by this package |
| VFS branch integration | ADAPTER CONTRACT ONLY | VFS core is now merged; ESM still has only an abstract mount interface and no concrete VFS adapter |
| ESS / process / IPC | BLOCKED | No accepted service ABI available |
| Kernel / QEMU / hardware | NOT TESTED | Host tests are not target evidence |

Independent host review on 2026-12-22: Debug and Release builds/CTest passed; GCC `-fanalyzer` passed. The archive reports ASan/UBSan success, but the review container could not independently run ASan because of allocator preload/shadow-memory constraints. See `Build-Logs/INDEPENDENT-REVIEW.md`.

Acceptance is partial. Do not describe ESM as a production storage service.
