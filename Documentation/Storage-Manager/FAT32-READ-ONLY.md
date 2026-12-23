# EXILE-OS FAT32 Read-Only Filesystem Driver

## Status

The read-only driver is merged in EXILE-OS PR [#395](https://github.com/Bryanna-21/EXILE-OS/pull/395). A follow-up host disk-image regression is under review in [#396](https://github.com/Bryanna-21/EXILE-OS/pull/396). Neither change establishes a production kernel storage path or QEMU guest mount.

Code location:

- `Userland/StorageManager/include/exile/storage/fat32.hpp`
- `Userland/StorageManager/src/fat32.cpp`
- `Userland/StorageManager/tests/fat32_tests.cpp`

## Architecture

The FAT32 driver implements the Storage Manager `FilesystemDriver` contract. Its mounted instance also implements the VFS `Filesystem` interface through `VfsFilesystemInstance`, so the existing Storage Manager VFS adapter receives the real disk-backed filesystem object.

The driver accesses media through `DeviceRegistry` using the selected `Partition`. It does not bypass the registry or issue raw controller I/O. Device lifetime remains protected by the mount pin held by Storage Manager until successful unmount.

The implementation is read-only by design. The VFS capability report advertises reads, directory enumeration, persistence, and block backing while disabling writes, creation, removal, rename, and truncate. Mutation methods return the VFS read-only error.

## Mount-time validation

The driver checks the FAT32 boot-sector signature and rejects non-FAT32 BPB layouts. It validates:

- Logical sector size against the registered block-device sector size.
- Power-of-two sectors per cluster and supported cluster geometry.
- Reserved-sector count, FAT count, FAT32 FAT-size field, and FAT version.
- Volume sector count against the selected partition boundary.
- FAT capacity against the computed data-cluster count.
- The FAT32 minimum cluster-count threshold and root-cluster range.
- Reserved FAT entries before exposing the filesystem.

The implementation currently accepts one or two FAT copies only in mirrored mode and reads allocation entries from the first FAT. Volumes that select an active FAT with mirroring disabled are rejected. FAT-copy consistency is not compared, and the driver does not perform writable FAT mirroring or repair.

## Read and namespace behavior

The driver implements:

- Root and subdirectory lookup.
- Case-insensitive path component matching.
- Short 8.3 names.
- VFAT long-name decoding for basic UTF-16 BMP code points, gated by the directory-entry checksum.
- Directory enumeration.
- File reads at arbitrary offsets across cluster boundaries.
- Bounded cluster-chain traversal with cycle detection.
- Bounds checks for volume sectors, cluster identifiers, and file data.

Malformed or cyclic cluster chains are surfaced as I/O errors rather than followed indefinitely. Unsupported filesystem layouts are rejected during mount.

## Explicit limitations

This is an initial read-only FAT32 implementation, not a complete FAT-family stack.

- No writes, allocation, deletion, rename, truncate, or metadata updates.
- No exFAT, FAT12, or FAT16 support.
- No FAT repair, journaling, or recovery.
- Only the first FAT copy is consulted; mirrored-copy consistency is not compared.
- FSInfo and backup boot-sector contents are not used for allocation or recovery.
- VFAT handling does not yet provide full Unicode normalization or supplementary-plane surrogate-pair conversion.
- DOS timestamps, attributes beyond file/directory classification, and ownership are not exposed as rich VFS metadata.
- No kernel-target, QEMU boot, physical controller, or hardware validation is claimed.

## Host integration tests

The existing unit/integration tests construct standards-sized FAT32 volumes on a memory-backed block device, discover their MBR partitions through the Partition Manager, register the FAT32 driver, and mount through Storage Manager and the merged C++ VFS adapter. They exercise VFS metadata lookup, directory enumeration, reads across a fragmented cluster chain, read-only enforcement, cyclic-chain rejection, and malformed boot-sector rejection.

Follow-up code PR [#396](https://github.com/Bryanna-21/EXILE-OS/pull/396) adds a file-backed block-device path. It writes a deterministic FAT32 fixture to a disk-image file, then reopens that file as a block device and exercises MBR discovery, mount, VFS lookup/read/enumeration, read-only capabilities, unmount, and device removal. This is host image-file integration; it is not a QEMU guest test and does not exercise a physical controller.

## Runtime integration boundary

The C++ Storage Manager and C++ VFS are currently host-testable components. The EUK kernel has a separate Rust block-I/O trait in `Nebula-Kernel/Source/EUK/src/block.rs`, but no production storage-controller driver is connected to it. The EUK `src/vfs.rs` module provides bounded node metadata and path validation; it is not a disk-backed VFS implementation and does not mount the C++ FAT32 driver. The userland `StorageMonitor` observes storage metadata through sysfs; it is not a block-device provider for ESM.

Therefore, attaching a FAT32 image to QEMU would not make it visible to ESM inside the guest. A real guest mount requires an implemented controller driver, a defined kernel-to-userland block-device transport and ownership model, and a userland storage service wired to that transport and the OS's actual VFS. Those interfaces must be designed from the repository's existing process, IPC, device, and service contracts; this FAT32 change does not invent them. No QEMU disk-mount success is claimed.

## Next engineering steps

1. Complete exact-branch CI for code PR #396 and repair any compiler, test, sanitizer, analyzer, or quality-gate findings.
2. Build the missing production storage path: select and implement a supported QEMU storage controller against the existing PCI/resource and device-lifecycle policy; define and review the kernel/userland block-device transport and service lifecycle using established IPC/security contracts; connect a real userland filesystem service to the actual OS VFS.
3. Add QEMU tests using a generated FAT32 disk image, covering device discovery, partition discovery, mount, directory enumeration, file reads, removal/unmount behavior, and corrupt-media rejection. Only report QEMU success when the guest executes those checks.
4. Expand image tests for multi-cluster directories, VFAT sequence validation, invalid FAT links, truncated chains, and partition-boundary attacks.
5. Consider writable FAT32 only after the read-only guest path and corruption handling are accepted.
