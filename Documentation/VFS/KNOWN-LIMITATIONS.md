# Known limitations and acceptance blockers

1. **No disk filesystem.** The only backend is volatile `exile-memfs`. No partition parser, FAT, ext4, NTFS, or on-disk metadata exists.
2. **No Storage Manager integration.** The repository search found browser `StorageManager` classes, not the OS Storage Manager service contract. EUK `block.rs` exposes a checked block-device trait, but there is no production filesystem adapter contract.
3. **No ESS integration.** The separately delivered ESS prototype has a platform backend seam, but no stable accepted user-space lifecycle/IPC ABI is available in the inspected repository.
4. **No syscall or IPC ABI.** No file-related syscall ABI is added or claimed.
5. **No process-scoped descriptors.** Descriptor slots belong to a VFS object. `close_all()` is a handoff seam, not D5 process-exit integration.
6. **No mount namespaces.** The VFS has one namespace and one cwd. It does not isolate processes or containers.
7. **No symlinks, hard links, device nodes, ACLs, xattrs, chmod/chown, sticky bits, or executable loading.** Unsupported operations are explicit.
8. **Mount options partial.** `read_only` is enforced. `no_exec` and `no_suid` are stored but cannot be enforced without execution/privilege-transition APIs.
9. **No caching.** Deliberately omitted pending invalidation and durability semantics.
10. **No crash consistency.** There is no journal, fsync, recovery, or durable write ordering.
11. **Concurrency model is conservative.** A single VFS mutex serializes descriptor operations; each backend has its own mutex. `open()` revalidates its mount while holding the namespace lock and publishes a descriptor before releasing it. Rename holds the namespace lock while checking mount topology and performing the backend rename. Unmount refuses a mount containing the current working directory. Other path operations retain a shared backend reference and may finish after a concurrent unmount detached that mount.
12. **Open descriptions are path-backed, not inode-backed.** An open handle retains the filesystem and backend-local path, not a stable node reference. Renaming or unlinking an open file can therefore make later operations through that handle return `not_found`; POSIX unlink/rename lifetime semantics are not claimed.
13. **Backend exception safety is not complete.** The reference backend reports ordinary capacity and I/O errors, but not every standard-library allocation point is translated to `Error`; allocation exceptions may escape. Directory-tree rename is not crash-atomic.
14. **No target evidence.** No EUK target build, QEMU, or physical-hardware run was performed.

## Required next work

- Define and accept Storage Manager, block-device capability, and on-disk filesystem adapter contracts.
- Implement and test a persistent filesystem backend and storage failure/recovery behavior.
- Define process-scoped descriptor ownership and D5 cleanup integration.
- Define a capability-controlled VFS service IPC/syscall ABI with GUARDIAN authorization and mount namespace policy.
- Integrate service lifecycle with ESS only after its production process/IPC adapters exist.
- Add QEMU tests for mounted storage and failure recovery, then physical hardware validation.
- Decide whether the small EUK `vfs.rs` node primitive is to be extended or retired; do not silently replace it or wire this host C++ core into the kernel.
