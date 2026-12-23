# EXILE-OS FAT32 Read-Only Filesystem Driver

## Status

The implementation is being introduced in EXILE-OS PR [#395](https://github.com/Bryanna-21/EXILE-OS/pull/395). This document describes the proposed driver at the current branch revision. It is not evidence of a completed kernel, QEMU, or hardware integration.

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

The image-backed tests construct standards-sized FAT32 volumes on a memory-backed block device, discover their MBR partitions through the existing Partition Manager, register the FAT32 driver, and mount through Storage Manager and the merged VFS adapter. They exercise VFS metadata lookup, directory enumeration, file reads crossing a fragmented cluster chain, read-only enforcement, cyclic-chain rejection, and malformed boot-sector rejection.

The repository's Debug, Release, ASan/UBSan, GCC analyzer, Storage Manager, and VFS regression checks remain required. Their result must be taken from the exact PR #395 workflow run; this document does not pre-announce a passing result.

## Next engineering steps

1. Complete exact-branch CI and repair all compiler, test, sanitizer, and analyzer findings.
2. Expand image tests for fragmented files, multi-cluster directories, VFAT names, invalid FAT links, cycles, truncated chains, and partition-boundary attacks.
3. Add cross-checks for FAT copies and stronger VFAT sequence validation.
4. Exercise real disk-image mounting in QEMU after a supported runtime block-device path exists.
5. Consider a separate writable FAT32 milestone only after the read-only implementation is accepted and its corruption handling is well covered.
