# File operations, descriptors, errors, and performance

## Operations implemented

- open/create regular file; close; read; write; seek; truncate;
- stat metadata;
- mkdir; rmdir; unlink; directory enumeration;
- rename within one filesystem;
- mount, nested mount, unmount, root mount;
- duplicate descriptor with shared open-file-description offset;
- close-all cleanup adapter.

Cross-filesystem rename returns `unsupported`. Directories are enumerated through `enumerate()` rather than opened as file descriptors. Symlinks, device nodes, hard links, chmod/chown, fsync, and executable loading are unsupported.

## Error behavior

`Error` values distinguish invalid arguments/paths, bounds, missing/existing objects, wrong node types, permission denial, read-only mounts, invalid/stale handles, unsupported operations, capacity exhaustion, busy mounts, backend I/O failures, and link-loop reservation. Unsupported operations never return success.

## Caching and buffering

No metadata cache, dentry cache, read-ahead, write-back buffer, or page cache is implemented. The current architecture has no cache invalidation, write ordering, or durability contract; adding caches now would risk stale permissions and metadata.

## Resource bounds

- normalized path: 4096 bytes;
- component: 255 bytes;
- descriptors per VFS instance: 256;
- reference MemFS byte capacity: configurable, default 4 MiB.

The C++ standard library may allocate dynamically. This is not a `no_std` implementation.

## Explicit semantic limits

Open descriptions currently retain a backend-local path rather than a stable inode/node reference. If an open file is renamed or unlinked, later descriptor I/O may return `not_found`; stable POSIX inode lifetime semantics are not claimed. Directory-tree rename is not crash-atomic, and not every C++ allocation exception is converted into a VFS error.
