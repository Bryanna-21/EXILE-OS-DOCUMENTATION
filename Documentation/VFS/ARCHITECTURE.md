# VFS architecture and ownership model

## Layering

1. **VFS namespace and descriptor core** (`Vfs`) normalizes paths, selects a mounted filesystem, enforces mount policy, manages open descriptions, and delegates filesystem-specific work.
2. **Filesystem driver contract** (`Filesystem`) defines the operations and capabilities a backend must implement. VFS does not assume an on-disk format.
3. **Reference backend** (`MemoryFilesystem`) implements a bounded, volatile hierarchical tree for tests and bring-up.
4. **Platform adapters (future)** connect storage, block I/O, authorization, process identity, IPC, and service lifecycle. None are represented as production adapters in this delivery.

## Ownership and lifetime

- Mount records own `shared_ptr<Filesystem>` references.
- Open-file descriptions own a backend reference and normalized backend-local path. They are path-backed rather than inode-backed; an unlink/rename may make subsequent operations through an existing descriptor return `not_found`.
- Descriptor slots own shared references to open-file descriptions. Duplicated descriptors share the same offset, access mode, and the credentials snapshot taken at open, matching open-file-description semantics. Read/write/seek operations do not accept caller-supplied credentials; authority is fixed at open. A production adapter must construct that credential snapshot from kernel-owned process identity.
- Descriptor handles carry a slot and generation. Closing increments the generation; stale handles fail.
- `open()` revalidates the selected mount while holding the namespace lock, reserves descriptor capacity before create/truncate side effects, and publishes the descriptor before releasing the lock. Other in-flight path operations retain their backend `shared_ptr` even if a concurrent unmount removes the mount record; they may finish against the detached backend. New path resolutions cannot find that mount.
- A mounted filesystem with open descriptors cannot be unmounted. A parent mount with nested mounts cannot be unmounted. Root unmount is refused.

## Synchronization

- `Vfs` protects mount records, cwd snapshots, and descriptor state with one mutex. This serializes descriptor offset updates, including concurrent reads/writes on the same descriptor.
- Each `MemoryFilesystem` protects its node map and data with its own mutex.
- Lock order is VFS mutex then backend mutex only in mount validation; normal path operations release the VFS mutex before entering the backend. Backends must never call back into `Vfs`.
- There is no asynchronous I/O or cache lock hierarchy in this implementation.

## Mount behavior

- A root mount at `/` is required for normal path resolution.
- The mounted filesystem must expose a directory at `/`; a nested mount target must already exist as a directory in its parent filesystem.
- The longest matching mount prefix wins, with component-boundary matching (`/vol` does not match `/volume`). Path normalization clamps `..` at the deepest mounted root already traversed, so a path such as `/mnt/../../etc` remains under `/mnt` rather than escaping into the parent filesystem.
- Nested mounts are allowed; a mount cannot be removed while a child mount exists.
- Mount and unmount require `Credentials::privileged`. This is a host policy gate, not a GUARDIAN adapter.
- `read_only` is enforced for mutating operations. `no_exec` and `no_suid` are retained as mount metadata but are not enforced because execution and privilege-transition operations do not exist in this API.

## Path resolution

`normalize()` creates a canonical absolute path:

- absolute inputs are rooted at `/`;
- relative inputs are joined to a cwd snapshot;
- repeated `/` and `.` are removed;
- `..` removes one component but clamps at the namespace root and at the deepest active mount root, preventing a path from escaping upward through a mounted filesystem;
- maximum total path is 4096 bytes and maximum component is 255 bytes.

Before backend access, `resolve()` chooses the longest mount prefix and checks execute/search permission on the backend root and each traversed parent directory. Symlink expansion is not supported; symlink creation returns `unsupported`, so there is no symlink loop or link-based escape path.

## Metadata and permissions

Metadata includes node type, size, mode, uid, gid, and inode. The reference backend applies owner/group/other mode bits for read, write, and execute/search. `stat` requires traversal permission on parent directories but does not require read permission on the file itself. ACLs, extended attributes, chmod/chown, sticky-bit semantics, setuid execution, and capability-derived per-object rights are not implemented.
