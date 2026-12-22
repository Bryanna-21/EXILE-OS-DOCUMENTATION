# EXILE-OS Virtual File System (VFS)

## Scope

This package implements a portable C++17 VFS core and an in-memory reference backend. It provides a uniform path/mount/file interface and is deliberately separated from EUK's privileged mechanisms. It does not provide a production VFS daemon, disk filesystem, syscall ABI, or boot integration.

## Architecture decision

The current repository's EUK `src/vfs.rs` is a bounded `no_std` node metadata/path-validation primitive, not a complete mounted filesystem. EUK `src/block.rs` provides checked block I/O through `BlockDevice`, but no disk filesystem adapter is currently exposed. D5 process lifecycle and D6 capability/IPC exist, but the K-Service manifest still records general user-service syscall/IPC integration as incomplete. ESS was previously delivered as a separate host-tested implementation archive and is not present as a committed subsystem in the inspected main tree.

Accordingly this VFS is a **host-testable user-space library core**. The filesystem backend contract is independent of the block-device implementation. Future privileged storage access must be supplied through a capability-checked adapter once the Storage Manager and D6/user ABI contracts are accepted. The library does not call kernel internals or Serenity APIs.

## Delivered source

- `Userland/VFS/include/exile/vfs/vfs.hpp`
- `Userland/VFS/src/vfs.cpp`
- `Userland/VFS/CMakeLists.txt`
- Tests: `Userland/VFS/tests/vfs_tests.cpp`, built with `Userland/VFS/tests/CMakeLists.txt`.

## Main interfaces

- `Filesystem`: filesystem type, node-type support, capabilities, create/remove/stat/access/read/write/truncate/rename/enumerate.
- `MemoryFilesystem`: bounded in-memory reference implementation (`exile-memfs`). It is volatile and not a disk format.
- `Vfs`: filesystem type registration, factory-backed and explicit-instance mounting, unmounting, path normalization/resolution, cwd, file handles, file and directory operations, and filesystem capability reporting.
- `Handle`: slot plus generation. A stale generation is rejected.

## Build

Run from the package root:

```sh
cmake -S VFS-TESTS -B build/vfs -DCMAKE_BUILD_TYPE=Debug
cmake --build build/vfs --parallel
ctest --test-dir build/vfs --output-on-failure
```

The repaired host suite reports 42 passing cases. See `VFS-DOCUMENTATION/TESTING.md` for the current validation record and sanitizer-environment limitation.
