# OMNI B16 — Persistent Native PID 1 and Process Lifecycle

**Date:** 2026-12-18  
**Source repository:** [Bryanna-21/EXILE-OS](https://github.com/Bryanna-21/EXILE-OS)  
**Implementation PR:** [#301 — OMNI B16: persistent native PID 1 and process lifecycle](https://github.com/Bryanna-21/EXILE-OS/pull/301)  
**Implementation branch:** `omni/b16-persistent-native-pid1-2026-12-18`  
**Validated head commit:** `9b804c964702b09ce7ccb0faa0e71b22ab32c708`  
**Base commit:** `58eda7cb21340285591f3fa7727bace4734def9c` (B15 / PR #300 merge)

## Status

- **IMPLEMENTED:** B16 process-table and persistent PID 1 changes are present on the implementation branch.
- **TESTED:** Rust formatting, Clippy, hosted debug/release tests, and Zig Batches 2–6 regressions passed.
- **VERIFIED IN QEMU:** OMNI Migration Validation run [#274](https://github.com/Bryanna-21/EXILE-OS/actions/runs/50253546399) completed successfully, including real QEMU `pc` and `q35` boot jobs.
- **NOT YET MERGED:** PR #301 remains open and requires repository-owner review and merge.
- **NOT YET VERIFIED:** B17 native user-space child spawning, B18 operational supervision, B19 independent system acceptance beyond the currently tested configurations, and final Serenity removal.

## Implementation

B16 adds a bounded, `no_std` process table in `OMNI-Kernel/OMNI-Kernel-Batch-8/src/process_table.rs`. It records process identifiers, parent relationships, address-space identity, scheduler-thread binding, entry and stack metadata, lifecycle state, exit status, and resource-reclamation state.

The process table enforces:
- PID 1 reservation and monotonically increasing identifiers;
- bounded capacity and rejection of invalid or duplicate address-space ownership;
- parent-child relationships;
- checked lifecycle transitions for created, runnable, running, blocked, and exited processes;
- scheduler-thread binding;
- cleanup-gated reaping, including child-before-parent reclamation;
- rollback of unpublished reservations without PID reuse.

The native-init path no longer relies on a shared global user-entry tuple or shared global IRET frame. The process identifier is passed through the scheduler argument, and each thread constructs its user return frame on its scheduler-owned kernel stack. Scheduler hooks and syscall boundaries update the process lifecycle.

The native PID 1 fixture now registers its service, blocks in an actual IPC receive, remains alive while the scheduler waits for events, and exits through the cancellation-capability path used by the QEMU test. The scheduler idle path uses `sti; hlt`, rather than a busy-spin persistence loop. Address-space metadata, mapped pages, IPC/service capabilities, and process-table records are reclaimed before PID 1 is reaped.

## Validation evidence

The successful GitHub Actions run is [OMNI Migration Validation #274](https://github.com/Bryanna-21/EXILE-OS/actions/runs/50253546399), associated with validated head commit `9b804c964702b09ce7ccb0faa0e71b22ab32c708`.

| Check | Result |
|---|---|
| Rust formatting | PASS |
| Clippy | PASS |
| Rust hosted debug tests | PASS |
| Rust hosted release tests | PASS |
| Zig regressions, Batches 2–6 | PASS |
| Default CMake target selects OMNI ring 3 | PASS |
| Independent OMNI build-entry smoke test | PASS |
| QEMU `pc` boot suite | PASS |
| QEMU `q35` boot suite | PASS |
| Native-init persistence and cleanup scenario | PASS as part of QEMU `pc` suite |

The QEMU native-init expected transcript checks that PID 1 registered its service, remained blocked and alive while awaiting IPC, and then shut down with resources reclaimed. Hosted process-table tests cover PID uniqueness, multiple process records and parentage, lifecycle validation, capacity, rollback, and reclamation ordering.

## Scope and limitations

- B16 does not claim to implement the B17 authorized user-space process-spawn syscall or prove that PID 1 can launch a separately loaded child program. Those remain B17 requirements.
- B16 does not claim operational B18 service supervision or restart recovery.
- The current Batch 8 kernel is documented in source as a single-CPU x86-64 kernel. This validation is not SMP evidence.
- QEMU results cover the configured `pc` and `q35` test suites only; they are not evidence for untested physical hardware.
- The B16 PR is open and unmerged. The repository owner retains merge authority.
- Serenity source, the existing default boot behavior, and protected `Kernel/` paths were not intentionally changed by this B16 work. Serenity removal remains prohibited until B19 acceptance.

## Next dependency

After PR #301 is reviewed and merged by the repository owner, re-read the latest `main` commit and CI state before starting B17. Do not build B17 from an unmerged or stale base.
