# Storage Manager adapter boundary

No OS Storage Manager service contract was found in the inspected EXILE-OS main tree. Browser `LibWeb/StorageAPI/StorageManager` is unrelated. EUK `src/block.rs` exposes checked block request and `BlockDevice` traits, but no partition manager, persistent filesystem backend, or capability-controlled user-space storage endpoint is wired to VFS.

Future work must define device identity, block-size/capacity discovery, read/write rights, queueing, cancellation, error propagation, flush/durability semantics, and device removal/lifetime rules. A filesystem driver then implements `Filesystem` using that adapter. Do not grant a filesystem service raw device access without GUARDIAN/D6 authorization. This package includes no such adapter.
