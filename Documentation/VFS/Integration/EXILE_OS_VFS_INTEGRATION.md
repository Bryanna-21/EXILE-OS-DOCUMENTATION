# EXILE-OS VFS integration handoff

## Proposed repository destinations

- Code: `Bryanna-21/EXILE-OS/Userland/VFS/`
- Tests: `Bryanna-21/EXILE-OS/Userland/VFS/tests/`
- Docs: `Bryanna-21/EXILE-OS-DOCUMENTATION/Documentation/VFS/`

No GitHub writes were made as part of this ZIP delivery.

## Existing interfaces inspected

| Existing path / subsystem | Observed contract | VFS treatment |
|---|---|---|
| `Nebula-Kernel/Source/EUK/src/vfs.rs` | Bounded `no_std` node metadata, create/remove, basic absolute-path validation; no mounts or file data | Preserve; do not claim it is complete or replace it silently |
| `Nebula-Kernel/Source/EUK/src/block.rs` | Checked `BlockRequest` and `BlockDevice` read/write contract | Future privileged block adapter; not called by this VFS |
| D5 process lifecycle (`d5/process.rs`, `process.rs`) | Process metadata/launch foundation; integration/runtime constraints remain | Future process descriptor owner; not bound here |
| D6 IPC/capabilities (`d6/ipc.rs`, `d6/capability.rs`) | Kernel-owned handle/capability/IPC model; D6 service registry has no general file ABI | Future service transport and authority adapter; no ABI invented |
| K-Service manifest | General user-service ABI and arbitrary production service launch/restart remain incomplete | ESS lifecycle not wired |
| ESS previous independent archive | Portable policy core with PEM/GUARDIAN/D6 backend seam; production adapters pending | No dependency or calls added |
| `Userland/Libraries/LibWeb/StorageAPI/StorageManager.*` | Browser Storage API object | Not an OS Storage Manager; not reused |

## Adapter boundaries

### Storage Manager and block device

A future adapter should implement `Filesystem` over a separately authorized block-device object. It must consume the checked EUK block contract through a capability-controlled service boundary. This delivery does not map VFS paths directly to raw devices and does not claim block I/O.

### ESS

ESS may own VFS service lifecycle policy (start/stop/restart/dependency ordering) once a production service ABI exists. ESS must not own filesystem data operations or bypass GUARDIAN/D6 authorization.

### Process descriptors

The current `Handle` table is per `Vfs` instance. A future D5 process adapter should own a per-process descriptor table or map process-scoped handles to VFS open descriptions, enforce rights, and call cleanup on process exit. The current VFS instance has one global cwd and a host-only descriptor table. `close_all()` is only a host-tested cleanup primitive.

### IPC and syscalls

No syscall numbers, wire structures, or IPC message types are introduced. Define these in a separate ABI decision and acceptance task before integration.

### Boot path

No boot path, `Kernel/`, or kernel entry module was modified. VFS is not mounted at boot by this delivery.
