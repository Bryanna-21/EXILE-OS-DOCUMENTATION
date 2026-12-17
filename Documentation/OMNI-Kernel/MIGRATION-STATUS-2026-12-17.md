# OMNI Migration Status — 17 December 2026

## Verified revision and CI

- Code repository: `Bryanna-21/EXILE-OS`
- Code branch: `migration/omni-batch11-cross-space-followup-2026-12-17`
- Verified code commit: `2cf2c7ca9e87e820dfb80a5a108d49c35cd24d09`
- GitHub Actions run: [OMNI Migration Validation #54](https://github.com/Bryanna-21/EXILE-OS/actions/runs/50004456370)
- Result: **success** for all three jobs.

The run completed:
- Zig hosted regressions for Batches 2–6.
- Rust formatting, Clippy, and hosted debug/release regressions for Batches 7–11.
- Independent `OMNI-Kernel/build.sh` entry-point smoke test.
- Real QEMU boot cases on both `pc` and `q35`.

The QEMU harness runs the Batch 8 x86-64 image. Its `ring3` case links Batch 11 and exercises two user address spaces, CPL3 syscalls, cross-space IPC send/receive, invalid-pointer denial, and capability cleanup. This is QEMU evidence for that opt-in integration path; it is not SMP, physical-hardware, or complete-OS validation.

## Consolidated source inventory

The current `OMNI-Kernel/` integration tree contains the following file counts:

| Batch | Files | Scope |
|---|---:|---|
| 2 | 12 | Zig core interfaces and capability/IPC foundations |
| 3 | 16 | Zig lifecycle, allocator, concurrency and revocation |
| 4 | 13 | Zig IPC endpoints and capability transfer |
| 5 | 16 | Zig syscall, user-memory and wait foundations |
| 6 | 20 | Zig scheduler, context and architecture models |
| 7 | 15 | Rust scheduler, context switch and syscall entry |
| 8 | 41 | x86-64 boot image, paging, traps, timer and ring-3 |
| 9 | 12 | Rust ABI and end-to-end conformance |
| 10 | 15 | Rust ABI, IRQ locking and transactional map |
| 11 | 18 | Rust capability and IPC implementation |
| **Total** | **178** | **Batches 2–11** |

The 122-file subset requested for Batches 2–6 and 9–11 is present: 12 + 16 + 13 + 16 + 20 + 12 + 15 + 18 = 122.

## Source and documentation integrity findings

- The original `Meta/Experiments/OMNI-Kernel-Batch-2` through `Batch-10` trees remain available in the code repository.
- Every manifest-listed non-documentation file for Batches 2–10 was found in the corresponding `OMNI-Kernel/OMNI-Kernel-Batch-N/` integration directory.
- A Git blob comparison found the integration copies identical to their original source copies for Batches 2–6 and 10.
- The integration work intentionally changes five Batch 7 files, eight Batch 8 files, one Batch 9 test file, and two Batch 11 files (`Cargo.toml` and `src/lib.rs`). The original `Meta/Experiments` source trees remain unchanged. These 16 differences are integration deltas, not unexplained missing files.
- For Batch 11, all 18 source files exist in the original `Meta/Experiments` tree; 16 match the integration copy by Git blob SHA, while the two differences are integration dependency/documentation changes. All Markdown files listed by the Batch 2–10 manifests were found in the documentation repository under `source-tree/Meta/Experiments/OMNI-Kernel-Batch-N/`. The Batch 11 documentation set is also present under `source-tree/Meta/Experiments/OMNI-Kernel-Batch-11/docs/`.
- **Integrity gap:** Batch 11 has no tracked `manifest.json` in the repository snapshot. Its `build_package.py` generates a manifest and SHA256SUMS for a delivery archive, but those generated artifacts are not committed here. Therefore original package-level checksums/provenance cannot yet be independently reconciled. Do not invent or silently substitute an original manifest.

This audit establishes file presence and Git-blob equality where stated. It does not claim that every original archive checksum or byte-size entry has been revalidated.

## Migration boundary: what is not yet safe to remove

The independent OMNI build is real and no longer merely a hosted model, but it is not yet a complete replacement for the existing operating-system build:

1. The repository-root `CMakeLists.txt` still requires `CMAKE_SYSTEM_NAME=SerenityOS`.
2. The legacy `Kernel/CMakeLists.txt`, legacy kernel sources, and Exile boot integration remain.
3. The OMNI x86-64 image currently derives from Batch 8 with Batch 7, Batch 10, and Batch 11 libraries linked for the opt-in ring-3 path. It does not yet replace the complete filesystem, device, driver, service, and userspace environment.
4. `ExileKernel/` remains a separate Rust kernel and has not been replaced or reconciled with the OMNI boot path.
5. Batch 11's AArch64 sources are not evidence of a built or booted ARM64 kernel.

**Decision:** do not delete `Kernel/`, remove the root CMake build, or change the default boot path yet. Doing so now would remove the existing OS build before OMNI supplies an equivalent complete system build.

## Remaining work, in dependency order

1. Recover the original Batch 11 delivery archive/manifest, or create a separately labelled repository-snapshot manifest for the 18 tracked code files. Do not present reconstructed hashes as original archive provenance.
2. Keep the Batch 11 cross-space IPC QEMU transcript as a required regression and expand negative tests for capability rights, address-space teardown, IPC cancellation/timeouts, and scheduler hand-off.
3. Define the target OMNI system composition beyond the current kernel image: bootloader hand-off, memory map, storage/filesystem, device/driver model, service manager, initial userspace, and recovery/debug path.
4. Decide and document the disposition of `ExileKernel/` and the existing `Kernel/` components. Port required functionality; do not bulk-delete by directory name.
5. Build a replacement top-level build/image workflow that does not require the Serenity CMake toolchain and can reproduce the supported boot image from a clean checkout.
6. Run hosted regressions and QEMU `pc`/`q35` against that replacement path; only then propose changing the default boot path or retiring the legacy build.
7. Validate on physical hardware separately. QEMU success must not be represented as hardware certification.

## Change-control

This status document is on a separate branch in `EXILE-OS-DOCUMENTATION`. The code migration branch remains separate. No branch was merged, no pull request was closed, and no default-branch boot or build behavior was changed.
