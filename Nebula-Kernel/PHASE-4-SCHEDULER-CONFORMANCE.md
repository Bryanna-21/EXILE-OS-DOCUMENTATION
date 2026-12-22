# Nebula Kernel — Phase 4: Scheduler Conformance

**Status:** Scheduler host conformance gate passed. No production scheduler has been replaced.

**Main repository PR:** [#310 — Nebula Kernel: Phase 4 scheduler conformance gate](https://github.com/Bryanna-21/EXILE-OS/pull/310)

**Branch:** `nebula/phase-4-scheduler-conformance-2026-12-18`

## 1. Purpose

Phase 2 selected EUK `dispatch::Cluster` as the provisional scheduler architecture candidate, while requiring OMNI's stronger lost-wakeup/ticket behavior to be preserved. Phase 4 verifies the real source implementations side by side. It does not treat passing independent test suites as proof of semantic equivalence.

## 2. Executable host test gate

The new `ExileKernel/scripts/test_nebula_scheduler.py` runner:

1. Compiles the production EUK `thread.rs`, `runqueue.rs`, `sched.rs`, `kstack.rs`, `kthread.rs`, `spin.rs`, x86-64 `context.rs` and `switch.rs`, and `dispatch.rs` into one host test crate. Their embedded tests execute, including EUK dispatcher and host context-switch tests.
2. Compiles the same EUK production modules as a `no_std` library.
3. Runs the OMNI Batch 7 Cargo host test suite, including its real x86-64 context-switch assembly tests.
4. Checks that both suites actually register a nontrivial number of tests, preventing an accidentally empty test module from passing silently.
5. Runs OMNI Batch 7's `no_std` library check.

The path-filtered GitHub Actions workflow uses Rust 1.91.1.

## 3. Compatibility gaps that must remain visible

| Contract | EUK | OMNI Batch 7 | Required Nebula decision |
|---|---|---|---|
| Thread identity | EUK generation-checked `Handle` uses 32-bit slot and generation fields; a separate 64-bit `ThreadId` exists | `ThreadId` packs 16-bit slot and 16-bit generation into a 32-bit raw value | Define one canonical handle ABI; never silently truncate or reinterpret IDs |
| Wake-before-block | Scheduler records pending wake state and dispatch integrates scheduler/wait queues | Sequence ticket is incremented by wake; block commit compares the saved ticket | Preserve the stronger ticket/commit guarantee or prove an equivalent EUK protocol under all switch windows |
| Scheduling policy | Eight priority levels, round-robin and aging | Fixed-capacity FIFO scheduler without the EUK priority/aging policy | Decide whether OMNI FIFO is a compatibility mode or whether priority/aging becomes canonical; do not accidentally discard fairness behavior |
| Context frame | Six callee-saved GPRs plus return/trampoline slots; RFLAGS is not restored by the switch | Six callee-saved GPRs plus saved RFLAGS and return/trampoline slots | One assembly-verified frame layout and explicit interrupt-flag policy |
| FPU/SSE | EUK dispatcher has per-thread aligned FPU areas and CPU hooks for eager save/restore | OMNI context-switch ABI treats SIMD registers as caller-saved and does not save them in its switch assembly | Define kernel-thread SIMD ownership and preserve user FPU state across privilege/context transitions |
| Stack lifetime | Stack reclamation waits for incoming-stack switch completion; generation-bearing stack tokens | Stack canary and saved-RSP validation; scheduler commit/reap protocol | Preserve deferred reclamation, stack validation and no stale-stack reuse |
| CPU ownership | Per-CPU kernels in `dispatch::Cluster`, remote wake/kick and never-run-only migration | Explicitly uniprocessor scheduler runtime | Keep OMNI's runtime evidence single-CPU; validate EUK per-CPU hooks separately from QEMU/hardware acceptance |

## 4. Latest host-gate result

GitHub Actions run `50329169195` completed successfully on the latest Phase 4 implementation head:

- EUK production scheduler, dispatcher, stack and x86-64 context modules: **124 tests passed, 0 failed**.
- OMNI Batch 7 scheduler/context-switch crate: **60 tests passed, 0 failed**.
- EUK production modules compiled as `no_std`.
- OMNI Batch 7 passed its `no_std` library check.
- The GUARDIAN F6 scope/regression audit passed after adding only the two exact Nebula test paths.
- The GUARDIAN A2 manifest integrity and regression workflow passed after its stale workflow byte/hash record was refreshed; strict SHA-256 verification remains enabled.
- The A1–F6 combined regression/release-boundary audit passed.

This is host execution, compilation and repository-audit evidence only. It is not ring-0, QEMU, AP-startup, SMP-hardware or physical-hardware acceptance.

## 5. Evidence boundaries

- **Host tests:** real Rust scheduler logic and host-executable context-switch assembly.
- **no_std checks:** freestanding compilation of the selected modules/crate.
- **QEMU:** privileged execution, boot integration, interrupt behavior and SMP startup require separate tests.
- **Physical hardware:** remains unclaimed until tested on actual target hardware.

A passing host test does not prove ring-0 behavior, AP startup/offline recovery, IPI delivery, hardware FPU configuration or physical-hardware compatibility.

## 6. Phase 4 exit criteria

- EUK scheduler, dispatcher, stack and assembly tests execute from production source.
- OMNI scheduler and context-switch tests execute from production source.
- Both no_std compilation checks pass.
- Identity, wake/block race, timeout/cancel/kill ordering, scheduling fairness, context frame, FPU ownership and stack reclamation differences are explicitly reconciled.
- Existing repository audits and test suites remain unchanged and pass.
- No implementation is removed until the unified contract has equivalent or stronger tests and the selected runtime path is demonstrated.

## 7. Not authorized in this phase

- No scheduler replacement in the boot path.
- No syscall ABI or process identity changes.
- No deletion of either scheduler or source tree.
- No claims of QEMU or physical-hardware acceptance from this host gate.

**Next step:** reconcile the exact context-frame/FPU, thread-identity and wake-ticket semantics before proposing a production migration slice.
