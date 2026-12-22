# Repository reconnaissance record

**Inspected refs:**

- `Bryanna-21/EXILE-OS` main: `d3c6fb8a605e8a99f00270d8ce1296ff5ed514d5`
- `Bryanna-21/EXILE-OS-DOCUMENTATION` main: `797c79cc2d984d0713a2682fe8b9d5db3d464b15`

## Relevant source findings

| Path | Finding |
|---|---|
| `Nebula-Kernel/Source/EUK/src/vfs.rs` | Existing `#![no_std]` bounded node table; node metadata, create/remove, root initialization, and strict path validation only. No mount table, file data, descriptors, or filesystem driver interface. |
| `Nebula-Kernel/Source/EUK/src/block.rs` | Existing checked `BlockRequest`/`BlockDevice` abstraction with bounds and buffer-size checks. No disk filesystem driver is wired to VFS. |
| `Nebula-Kernel/Source/EUK/src/kernel.rs` | Current EUK entry module does not declare `mod vfs`; default boot path does not mount a filesystem. This delivery does not change that. |
| `Nebula-Kernel/Source/EUK/src/d5/process.rs` and `process.rs` | Process lifecycle/launch foundations are not a per-process VFS descriptor-table ABI. |
| `Nebula-Kernel/Source/EUK/src/d6/ipc.rs` | Kernel-owned IPC, capability, handle, endpoint, and wait model. It is not a file syscall contract. |
| `Nebula-Kernel/Source/EUK/src/d6/service.rs` | Explicitly a service registry/connection broker; documentation says no process spawning, dependency ordering, supervision tree, or persistence. |
| `Nebula-Kernel/Source/EUK/K_SERVICE_MANIFEST.json` | General user-service ABI and arbitrary production service startup/restart remain incomplete. |
| `Userland/Libraries/LibWeb/StorageAPI/StorageManager.*` | Web Storage API class, unrelated to an OS Storage Manager. |
| `Userland/Libraries/LibC/unistd.*` and `Userland/Utilities/runc/VFSRootContextLayout.*` | Existing POSIX-like mount APIs and VFS code belong to the Serenity-derived userland tree. Not adopted as the independent EUK VFS implementation. |

## ESS boundary

The previously delivered ESS archive is a separate host-tested prototype, not committed source in the inspected `main` tree. Its policy core delegates process launch, authorization, IPC, endpoint, and capability operations through a backend seam. This package does not claim or add production adapters.

## Decision

Build a separate, portable C++17 VFS library core at `Userland/VFS/` with a filesystem driver interface and in-memory reference backend. Keep it outside `Kernel/`, do not wire it into the boot path, and do not invent syscall/IPC/storage contracts. Use this as a reviewable host implementation while the OS-level interfaces are specified and accepted.
