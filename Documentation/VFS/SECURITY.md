# VFS security model

## Enforced in this host-tested core

- Canonical path parsing with bounded length/component size, namespace-root clamping, and mount-root clamping for parent traversal.
- Component-boundary mount matching and longest-prefix resolution.
- Parent-directory execute/search checks during traversal.
- Owner/group/other mode-bit checks for backend reads, writes, creates, removes, and enumeration.
- Privileged-only mount and unmount operations.
- Read-only mount mutation denial.
- Access-mode enforcement on open descriptors; open-time credentials are captured in the shared open-file description, and read/write/seek do not accept caller-supplied replacement credentials.
- Slot/generation validation for stale handles.
- Shared open-file-description lifetime for duplicated descriptors.
- Refusal to unmount filesystems with open descriptors, nested mounts, or a current working directory located inside the mount.
- Refusal to rename a directory containing a nested mount; mount topology is held stable during the rename operation.
- Explicit rejection of unsupported symlinks and device nodes in the reference backend.
- Null-buffer checks for nonzero read/write requests.

## Not enforced / not implemented

- Per-process mount namespaces or namespace isolation.
- GUARDIAN authorization/capability checks; `Credentials::privileged` is a host adapter seam, not production authority.
- Per-process descriptor ownership or D5 exit cleanup; `close_all()` is a host adapter operation.
- ACLs, extended attributes, chmod/chown, sticky bits, setuid execution, and device-node authorization.
- Symlink resolution, hard links, and path-based executable loading.
- Storage-device isolation, DMA protection, encryption, integrity verification, journaling, or crash recovery.
- `no_exec` and `no_suid` enforcement; there is no executable-open/exec operation in this API.

Do not treat this library as a security boundary until real process identity, capability, and namespace adapters are integrated and tested on the target OS.
