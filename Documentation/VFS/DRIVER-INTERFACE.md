# Filesystem driver interface

A backend implements `exile::vfs::Filesystem` and must provide:

- a stable `type()` identifier;
- node-kind support and a truthful `FilesystemCapabilities` value;
- create/remove/stat/access/read/write/truncate/rename/enumerate operations;
- explicit errors for unsupported or failed operations;
- internal synchronization and stable object lifetime while referenced by VFS.

The interface uses normalized backend-local absolute paths. VFS resolves mount boundaries before invoking the backend. A backend must not reinterpret `..`, follow untrusted symlinks, or call back into VFS.

`MemoryFilesystem` is the reference backend. It stores a tree in memory, enforces byte capacity, mode bits, directory emptiness, and file-type constraints. It does not persist data across process exit and is not a disk format.

`FilesystemCapabilities` distinguishes supported operations and identifies whether a backend is persistent or block-backed. The reference backend reports volatile and non-block-backed. The VFS masks write/create/remove/rename/truncate capabilities when a mount is read-only.

Future FAT or other disk drivers must be implemented independently and tested against the same contract. No FAT, ext4, NTFS, or other format is included or claimed.
