# OMNI B17 — Native User-Space Process Creation

**Date:** 2026-12-18  
**Source repository:** [Bryanna-21/EXILE-OS](https://github.com/Bryanna-21/EXILE-OS)  
**Implementation PR:** [#302 — OMNI B17 native user-space process creation](https://github.com/Bryanna-21/EXILE-OS/pull/302)  
**Implementation branch:** `omni/b17-native-user-process-spawn-2026-12-18`  
**Validated head:** `ba32dd6c04c0ea20aa1290ab8c3a805555aad736`  
**Base:** B16 merge commit `5a7f60e6fd54ffdb33703370c711794f71daeb33`

## Status

- **IMPLEMENTED:** bounded native user-space child-process creation and direct-child wait.
- **TESTED:** hosted Rust tests, formatting, Clippy, Zig Batches 2–6 regressions, CMake default-target selection, and independent OMNI build-entry smoke test.
- **VERIFIED IN QEMU:** full `pc` and `q35` boot suites, including separate B16 native-init regression and B17 native-spawn scenario.
- **MERGED:** implementation PR #302 was merged into `main` at merge commit `9a45ab468023fd45cd9460b75b3dbfeaf01ac66e` on 2026-12-18.
- **NOT CLAIMED:** B18 service supervision or B19 independent-system acceptance.

## Implementation

B17 extends the merged B16 process registry and persistent PID 1 runtime with two native OMNI syscall extensions. Existing B7 and B11 syscall numbers are not renumbered.

| Number | Operation | ABI |
|---|---|---|
| `0x1F9` | `SYS_PROCESS_SPAWN` | `RDI` points to a length-delimited module name; `RSI` is its length. Returns the positive child PID or a negative error. |
| `0x1FA` | `SYS_PROCESS_WAIT` | `RDI` is a direct child PID; `RSI` points to writable user memory for an `i64` exit status. Returns zero on success or a negative wait error. |

Spawn accepts a bounded ASCII module identifier, not a path or physical address. The name must resolve to one unique bootloader-provided Multiboot module. This forms the executable allowlist for this milestone. The existing static ELF64 parser and transactional loader validate and load the selected image.

Each child receives:
- a monotonically assigned PID and parent relationship;
- a distinct address-space ID and page-table root;
- independently mapped user ELF pages and stack;
- a scheduler-owned thread and kernel stack;
- process lifecycle and exit-status tracking.

The parent may wait only for a direct child, and the exit result is claimable once. The wait ABI writes the signed status through a validated user pointer and returns zero separately, so negative child exit statuses do not collide with kernel error codes. Scheduler-killed or faulted children are reconciled through their generation-tagged scheduler thread identity and bounded exit log.

Process resources are retained until scheduler execution is quiescent. Teardown removes IPC state and user metadata, unregisters the address-space root, reclaims allocator-owned user leaf frames and page tables, and reaps children before parents. The recursive address-space teardown preserves supervisor/kernel leaf mappings and is restricted to user leaves owned by the mapper's frame source.

## QEMU acceptance scenario

The QEMU harness now has separate variants:

- `native-init`: retains the B16 single-module persistent PID 1 regression.
- `native-spawn`: boots separately named `omni-init` and `omni-child` ELF modules. Ring-3 PID 1 spawns the child, waits for it, verifies exit status 7, then continues the existing service-registration, blocking IPC receive, cancellation, and teardown path.

The QEMU harness also verifies that generated GRUB configuration contains the native-init module command. A harness defect that emitted literal escaped newline characters instead of real GRUB configuration line breaks was corrected.

## Validation evidence

**OMNI Migration Validation #333 PASSED** on head commit `ba32dd6c04c0ea20aa1290ab8c3a805555aad736`.

- Rust formatting and Clippy: PASS.
- Rust hosted debug/release regression suites: PASS.
- Zig Batches 2–6 regression suites: PASS.
- Default CMake target selects OMNI ring 3: PASS.
- Independent OMNI build-entry smoke test: PASS.
- Full QEMU `pc` boot suite: PASS, including B17 native-spawn.
- Full QEMU `q35` boot suite: PASS, including B17 native-spawn.
- Repository Repairs workflow #7697: PASS.

[View OMNI Migration Validation #333](https://github.com/Bryanna-21/EXILE-OS/actions/runs/50259310918)

## Scope and limitations

- Executables must be preloaded as Multiboot modules; there is no VFS executable lookup.
- Only the existing static ELF64 load model is supported. Dynamic linking, interpreters, relocations, and shared libraries are not implemented by B17.
- No `fork`/copy-on-write, signals, SMP, or B18 service supervision is claimed.
- Child resources are reclaimed after scheduler quiescence, not immediately at exit.
- QEMU `pc` and `q35` are the tested virtual machine configurations; this is not physical-hardware acceptance.
- No files under the protected `Kernel/` tree were intentionally changed, and the default boot path was not replaced.
- Serenity removal remains deferred until the B19 independent-system acceptance gate.

## Next dependency

B17 is merged. Before beginning B18, re-read the latest `main` commit and CI state and verify that the merged B17 files remain present. Do not start B18 from an unmerged or stale base.
