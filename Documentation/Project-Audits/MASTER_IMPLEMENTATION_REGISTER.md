# EXILE-OS master implementation register — current-main snapshot

**Status:** Live implementation register; discovery remains incomplete.  
**Code repository:** `Bryanna-21/EXILE-OS`  
**Code baseline inspected:** `2b479424c05dbd6feea4eeaf1427abcb64f762de` (`main`)  
**Documentation baseline inspected:** `9309f2c81f50bdec8ee481d01cefb9b538aa4c6b` (`main`)  
**Date:** 2026-12-14

## 1. Scope reconciliation: the 72-roadmap index is missing

The two authoritative repositories were inspected by their Git trees and key architecture, roadmap, audit, manifest and acceptance files.

- The code repository tree contained 21,276 entries at the inspected baseline.
- The documentation repository tree contained 1,669 entries, including 1,019 Markdown/text/JSON/YAML files.
- The EUK K1 subsystem matrix contains **30 subsystem records**. These are subsystem inventory entries, not 30 independent roadmaps.
- The EUK K1 dependency register contains **9 milestone nodes** (K2-MEM, K2-TRAP, K2-SCHED, K3-PROC, K3-ABI, K4-SMP, K4-DEV, K5-REL and DEBUG), plus K1 as their predecessor baseline.
- The EUK roadmap describes **8 sequential milestone gates**.
- The non-kernel roadmap defines phases 0–7 and the milestone table defines M0–M7 plus M1b.
- The documentation repository does **not** expose an authoritative index enumerating 72 distinct development roadmaps, their IDs, titles and dependencies.

Therefore, the requested denominator of 72 cannot currently be verified. No synthetic roadmap IDs or invented completion counts are being created. The register below records the concrete, discoverable workstreams and marks the missing 72-entry catalog as a blocker. It must be expanded when the authoritative 72-roadmap index/source set is located.

## 2. Status definitions

- **COMPLETE:** all implementation and acceptance requirements are evidenced.
- **IMPLEMENTED — VALIDATION PENDING:** implementation is present, but required evidence is not complete.
- **PARTIALLY IMPLEMENTED:** some requirements are satisfied; explicit deliverables remain.
- **NOT IMPLEMENTED:** required functionality is absent.
- **BLOCKED:** a genuine dependency, tooling, hardware or architecture blocker prevents safe completion.
- **SUPERSEDED:** an accepted replacement makes the old implementation redundant.

Evidence classes are kept separate: static inspection, host tests, `no_std` compilation, native kernel build, QEMU boot, QEMU runtime, and physical hardware. A workflow definition or queued run is not a passing result.

## 3. Verified EUK dependency register

| Roadmap / milestone | Dependencies | Verified implementation evidence | Mainline status | Runtime status | Remaining work / acceptance |
|---|---|---|---|---|---|
| K1 — foundational integration audit | None | `K1_DEPENDENCY_REGISTER.json`, `K1_SUBSYSTEM_MATRIX.json`, `K1_INTEGRATION_AUDIT.md` | **COMPLETE** as the audit/inventory milestone only; this does not mean the OS is complete | Static inventory; no blanket runtime claim | Preserve the accepted baseline; correct the inventory when source changes |
| K2-MEM — memory ownership and protection | K1 | H1/H2 ownership, U2/U3 integration, E3 general mapping/protection/unmap, active-root map/unmap and transactional rollback; `K2_MEMORY_ACCEPTANCE.md` | **MERGED — K2-MEM accepted on main** | After PR #220 merged, K2 memory workflow [49240850143](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49240850143) passed: H2 ownership (29 tests), E3 host/`no_std` (170 E3 tests), combined U2/U3 (144 tests), default boot/fault matrix, inactive-root E3 fault sweep with CR3 unchanged, and active-root E3 map/unmap on both `pc` and `q35` (exit 33, U2 active-state marker). The subsequent current-main native x86-64 build passed in run [49255007063](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49255007063). | K2-MEM is accepted; the current-main native x86-64 build passed in run 49255007063; preserve the inactive-root and active-root evidence boundaries; K2 overall trap/controller/scheduler acceptance remains separate |
| K2-TRAP — traps and interrupt foundation | K2-MEM | Existing GDT/IDT/trap, PIC/PIT and K2 MMIO paths; `K2_RUNTIME_INTEGRATION.md` | **CURRENT-MAIN RUNTIME MATRIX PASSED — broader acceptance pending** | Current-main run [49243096680](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49243096680) passed pc/q35 traps, PIC/PIT IRQ, local APIC mapping, HPET timer selection, scheduler preemption and FPU/SSE isolation. The passed matrix is being re-recorded against current main in PR #242; its K2 trap/scheduler rerun is queued. IOAPIC routing/delivery/EOI is not established. | Complete controller-specific runtime evidence and IRQ-safe teardown; include it in K2 combined acceptance |
| K2-SCHED — scheduling and preemption | K2-TRAP | Existing scheduler/context-switch path and `--k2-sched` integration | **CURRENT-MAIN RUNTIME MATRIX PASSED — broader acceptance pending** | Current-main run [49243096680](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49243096680) passed timer-driven scheduling and x87/MXCSR isolation on pc/q35, including combined trap/IRQ/scheduler. The current-main repeat workflow is queued in PR #242. No SMP scheduling claim. | Include the runtime matrix in K2 combined acceptance; integrate blocking/wake and safe reclamation with K3 lifecycle |
| K3-PROC / K3-ABI — process, privilege, syscall and IPC runtime | K2-MEM, K2-SCHED, K2-TRAP | D5 process/address-space owners; G4 ELF; B3/B4 IPC; D6 capabilities; G5 caller binding and user-copy/return validation; `K3_MANIFEST.json` | **PARTIALLY IMPLEMENTED — combined runtime candidate; pc/q35 acceptance pending** | Mainline contains the opt-in two-process D5 candidate, per-thread kernel stacks, TSS.RSP0/SYSCALL stack updates, CR3 handoff, live IPC and user-fault containment. PR #225 added host cancellation/timeout tests and `IpcSendHandle=7`; PR #226 repaired post-merge baseline/rustfmt handling; PR #235 merged live ring-3 CANCEL-right transfer/cancellation and PIT-driven timeout path, but its K3 acceptance job stopped at a manifest audit failure and its lint/K5 checks also failed. PR #241 merged to main at `2b479424`, combining the PIT timer → D3 scheduler tick/D6 timeout hook with additive `IpcClose=12`, `EBADF=-9` stale-handle rejection, negative-rights coverage, explicit close-handle host coverage and 32-cycle process/handle reclamation stress. Its post-merge mainline lint run [49280558533](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49280558533) found only rustfmt differences in the new K3 tests/syscall arm; the K3-specific and broader PR-event workflows remain queued. PR #242 applies the exact formatter fixes and refreshes K2/K3/K4/K5 baselines to `2b479424`; its complete validation matrix is queued. No K3 runtime acceptance is claimed until the pc/q35, host/no_std, lint and broad checks pass. | Pass current-main pc/q35 for two-process isolation, stack/CR3/TSS switching, timed IPC expiry, cancellation, capability close/revocation, stale-handle rejection, user-fault containment and complete reclamation; then integrate K4 cross-CPU lifecycle |
| K4-SMP — multicore runtime | K2-SCHED, K3-PROC | Existing `src/smp/` owners; K4 adapters from PR #178; actual opt-in `smp_boot` path and `boot_test.py` matrix | **RUNTIME IMPLEMENTATION PRESENT — QEMU matrix evidence exists; cross-CPU teardown remains open** | Existing source performs AP trampoline installation, INIT/SIPI, AP online check-in, LAPIC IPI delivery, remote TLB shootdown acknowledgements, per-CPU timer preemption, FPU switching and per-CPU scheduler migration. The recorded `pc`/`q35` 1/2/4-vCPU matrix passed in run [49177236053](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49177236053). PR #220 K4 integration gate passed [49240849831](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49240849831), and its combined SMP/QEMU stress regression [49240849780](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49240849780) passed: pc 1/2/4-vCPU and q35 2/4-vCPU, AP startup, IPI, timers, locks, TLB shootdown, FPU and scheduler checkpoints. No physical hardware claim. | Complete cross-CPU process/thread teardown, AP offline/recovery, device/driver track and K3 dependency acceptance; preserve QEMU vs hardware distinction |
| K4-DEV — device and driver boundary | K2-TRAP, K3-ABI | I1/J1–J5 resource contracts; J5-to-J4 read-only firmware candidate bridge from PR #181 is merged; K4 device admission/MMIO/DMA/driver-service policy adapters | **PARTIALLY IMPLEMENTED** | Policy and compile boundaries only; no complete driver process, real MMIO/IRQ programming, bus-mastering or IOMMU backend | Process-bound device capabilities, MMIO/IRQ/DMA lifecycle, IOMMU or explicit trusted-device policy, driver crash containment and revocation tests |
| K5-REL — boot trust, recovery and release | K3-ABI, K4-SMP, K4-DEV | K5 recovery-policy primitives, manifest and fail-closed release audit | **PARTIALLY IMPLEMENTED — release blocked** | K5 Release Readiness audit passed on PR #220 [49240849788](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49240849788), and its audit/manifest correction is now in main; this validates predecessor inventory and release boundaries only. No cryptographic verifier, trust-root provisioning, key enrollment/revocation, anti-rollback backend, durable crash/update storage, power-loss recovery or signed release acceptance is claimed. | Complete K3/K4/K-SERVICE prerequisites, then implement and test verified boot, key lifecycle, monotonic rollback protection, durable recovery and reproducible signed artifacts |
| J1–J5 — device interrupt-resource lifecycle and firmware routing | K2-TRAP and device-resource predecessors | J1–J5 modules, manifests, acceptance records; PR #181 connects J5 normalized firmware candidates to J4 read-only planning | **PARTIALLY IMPLEMENTED** | J5-to-J4 normalized firmware bridge is merged; policy/host evidence only; J4/J5 do not program APIC/IOAPIC hardware | Validate MADT data against platform state, implement supported controller operations, route/delivery/EOI and failure recovery; provide QEMU and hardware evidence |

## 4. Other documented workstream families

| Workstream family | Source records found | Initial classification | Required follow-up |
|---|---|---|---|
| H1–H5 memory ownership/reclamation | H2 delivery/validation docs; H4/H5 manifests, architecture, testing and recovery records | H1/H2 foundations are present; H3 is compiled/dormant; H4/H5 are opt-in and not accepted as full runtime | Reconcile each H-series acceptance record with current mainline source and commit-bound CI/QEMU evidence |
| U1–U4 boot/high-half/trap work | UEFI boot/handoff/test matrix; U4 implementation plan/report; current U2/U3/U4 source gates | **PARTIALLY IMPLEMENTED**; explicit opt-in paths | Verify current QEMU outcomes and combined high-half/trap/runtime integration; no default boot activation without acceptance |
| F2–F7 VM and ownership work | Mission F scope, rollback, TLB, boot self-test and gap-closure docs | **PARTIALLY IMPLEMENTED**; host, hardware-emulation and runtime evidence must remain separate | Audit each mission's current source and test evidence; verify that rollback and TLB safety compose with K3/K4 |
| G1–G5 PCI, resource and process security work | G2–G5 manifests and source modules | **PARTIALLY IMPLEMENTED** | Verify live hardware admission boundaries, capability binding and process integration; no driver or DMA isolation claim from metadata alone |
| B/C/D integration foundations | B4 IPC integration, Mission C5 SMP integration, D5/D6 source | **PARTIALLY IMPLEMENTED** | Verify live kernel callers and QEMU execution, not only host model tests |
| GUARDIAN A–F / F5–F7 security phases | F7 security-release documentation, phase-specific source and CI workflows | **NOT YET CLASSIFIED** in this register | Inspect each original phase roadmap, current mainline source, PR history and required negative/runtime evidence before assigning status |
| Non-kernel M0–M7 program | `NON_KERNEL_ROADMAP.md`, `NON_KERNEL_ROADMAP_MILESTONES.md`, project audits | **PARTIALLY IMPLEMENTED / BLOCKED pending revalidation** | M0 host build stability is a predecessor; M1/M1b boot trust, M2 verified boot, M3 services, M4 logs/health/time, M5 app consolidation, M6 signed packages/updates, M7 install/recovery/reproducible release all need current evidence |
| OMNI-Kernel batches 1–11 | Experimental batch documents and reports | **SEPARATE EXPERIMENTAL TRACK; not accepted EUK implementation evidence** | Review disposition and architecture compatibility before any reuse; do not replace the original EUK kernel with this track |

## 5. Current implementation PRs (snapshot)

| PR | Scope | State | Evidence boundary |
|---|---|---|---|
| [#178](https://github.com/Bryanna-21/EXILE-OS/pull/178) | K4-SMP adapter integration | **Merged** | K4 adapters over existing SMP owners are in main; this does not establish AP startup, live IPI/TLB shootdown or multi-vCPU acceptance |
| [#180](https://github.com/Bryanna-21/EXILE-OS/pull/180) | K3 invalid-syscall QEMU smoke | **Merged** | Unknown syscall rejection is in the single-process ring-3 smoke path; multi-process isolation and IPC remain incomplete |
| [#181](https://github.com/Bryanna-21/EXILE-OS/pull/181) | J5/J4 read-only firmware bridge | **Merged** | Normalized firmware facts feed read-only J4 candidates; no APIC/IOAPIC hardware programming claimed |
| [#195](https://github.com/Bryanna-21/EXILE-OS/pull/195) | K2-MEM current-main repair and E3 inactive-root QEMU acceptance | **Merged** | E3 host/no_std tests plus QEMU physical-frame map/protect/unmap/teardown/fault-sweep with CR3 unchanged; no live CR3 activation or SMP claim |
| [#203](https://github.com/Bryanna-21/EXILE-OS/pull/203) | Earlier K3 dual-process/IPC candidate | Historical candidate; superseded by current-main K3 stack-switch source and #225 | Do not use its old validation state as current evidence |
| [#192](https://github.com/Bryanna-21/EXILE-OS/pull/192), [#193](https://github.com/Bryanna-21/EXILE-OS/pull/193) | Superseded K2 memory candidates | Closed, unmerged | #192 was repaired by merged #195; #220 subsequently completed active-root E3 map/unmap and K2/K4/K5 validation on main. Do not reopen either stale candidate |
| [#220](https://github.com/Bryanna-21/EXILE-OS/pull/220) | K2 active E3 validation and K2/K4/K5 audit alignment | **Merged**; K5, K2-MEM, K4, host, dependency audit, full validation, SMP/QEMU matrix, J3 and Guardian/J-series checks passed | Active E3 map/unmap passed on pc/q35; inactive-root E3 fault sweep retained CR3 unchanged; current-main native x86-64 build subsequently passed in run 49255007063. K2-MEM accepted; full K2 trap/controller/scheduler acceptance remains separate |
| [#225](https://github.com/Bryanna-21/EXILE-OS/pull/225) | K3 cancellation/timeout facade and additive ring-3 negative SEND syscall | **Merged** | Added D6 host cancellation/timeout coverage and `IpcSendHandle=7`; not K3 runtime acceptance by itself |
| [#226](https://github.com/Bryanna-21/EXILE-OS/pull/226) | Post-merge K3/K2 audit baseline and Rust formatting repair | **Merged** | Stabilized immutable PR-base audits and formatting; its original K3 QEMU candidate did not establish full K3 acceptance |
| [#235](https://github.com/Bryanna-21/EXILE-OS/pull/235) | Live ring-3 CANCEL-right transfer/cancellation and timer-driven IPC | **Merged** | Mainline source integration is present; K3 workflow stopped at a manifest-contract failure, lint failed, and K5 audit was blocked by the same K3 audit. No pc/q35 K3 acceptance is claimed |
| [#241](https://github.com/Bryanna-21/EXILE-OS/pull/241) | Combined PIT-timed IPC, live capability close/revocation, stale-handle denial and repeated reclamation stress | **Merged** at `2b479424` | Implementation is on main; post-merge and PR-event workflows are queued. Includes timer expiry, cancellation, `IpcClose=12`, `EBADF=-9`, host close/negative-rights/32-cycle tests, and pc/q35 marker checks. No K3 acceptance until all checks and QEMU runtime pass |
| [#242](https://github.com/Bryanna-21/EXILE-OS/pull/242) | Post-merge K3 rustfmt repair and K2/K3/K4/K5 baseline refresh | **Open draft; based on `2b479424`; full validation queued** | Applies the exact rustfmt output from mainline lint run 49280558533 and scopes the audit to eight changed files; no runtime behavior changes and no K3 acceptance claim |
| [#236](https://github.com/Bryanna-21/EXILE-OS/pull/236), [#237](https://github.com/Bryanna-21/EXILE-OS/pull/237), [#238](https://github.com/Bryanna-21/EXILE-OS/pull/238), [#239](https://github.com/Bryanna-21/EXILE-OS/pull/239), [#240](https://github.com/Bryanna-21/EXILE-OS/pull/240) | Intermediate K3 capability-close, PIT timer, and formatting candidates | Closed unmerged; superseded by #241; branches retained | Their changes are combined in #241; do not merge the intermediate candidates |
| [#224](https://github.com/Bryanna-21/EXILE-OS/pull/224) | K2-TRAP/K2-SCHED current-main pc/q35 QEMU rerun | Closed unmerged; branch retained | Its QEMU matrix run [49243096680](https://github.com/Bryanna-21/EXILE-OS/actions/runs/49243096680) passed traps, PIC/PIT IRQ, local APIC mapping, HPET timer, timer preemption and FPU/SSE isolation; PR #241 refreshes manifests and reruns current-main validation |
| [#223](https://github.com/Bryanna-21/EXILE-OS/pull/223) | K3 D6 IPC rights-gated cancellation/timeouts and ring-3 negative SEND authorization | Closed unmerged; branch retained | Its implementation was rebuilt in merged #225/#226 and extended in #235/#241; do not merge this stale branch |
| [#202](https://github.com/Bryanna-21/EXILE-OS/pull/202) | K4 audit and combined `--k4 --smp` no_std validation | Open draft; K4 audit/host/no_std passed, SMP QEMU queued | Audits the existing C5 AP startup, IPI, remote TLB shootdown and per-CPU scheduler owners; no duplicate SMP implementation and no physical-hardware claim |
| [#201](https://github.com/Bryanna-21/EXILE-OS/pull/201) | Earlier current-main K3 dual-process port | Open draft; superseded by #203 | Replaced by #203, which adds live IPC and user-fault containment and is rebased to the latest main baseline |
| [#196](https://github.com/Bryanna-21/EXILE-OS/pull/196) | K3 D5 host regression runner | Closed, unmerged | Its D5 address-space/process host tests were incorporated into the dual-process K3 candidate |
| [#190](https://github.com/Bryanna-21/EXILE-OS/pull/190) | Initial CI baseline repair | Closed, unmerged | Closed from the owner account before validation completed; no changes reached main |
| [#187](https://github.com/Bryanna-21/EXILE-OS/pull/187), [#188](https://github.com/Bryanna-21/EXILE-OS/pull/188) | Superseded PR #180 backup branches | Closed, unmerged | Their ring-3 smoke changes were already represented on main; stale manifests/audits were not merged |

PR #179 was closed as a true duplicate of #181 after all eight changed-file blob SHAs were verified identical. No implementation was merged by that closure.

## 6. Critical dependency chain

```text
K1
 └─ K2-MEM
     └─ K2-TRAP
         └─ K2-SCHED
             └─ K3-PROC
                 └─ K3-ABI
                     ├─ K4-DEV
                     └─ K4-SMP (also requires K2-SCHED)
                         └─ K5-REL (requires K3-ABI + K4-SMP + K4-DEV)
                             └─ DEBUG / release acceptance
```

J1–J5 device interrupt ownership and routing depend on the interrupt/device foundations and feed into K4-DEV. Non-kernel M0 host-build stability is a separate prerequisite for the legacy desktop/service build and must not be confused with EUK's no_std kernel build.

## 7. Immediate execution queue

1. Preserve K2-MEM acceptance from merged #220: E3 host/no_std, H2 ownership, combined U2/U3, inactive-root rollback/fault-sweep and active-root E3 map/unmap on pc/q35 passed; current-main native build passed in run 49255007063. K2 trap/IRQ/scheduler/FPU and IOAPIC/IRQ teardown evidence remain separate.
2. Complete K3 on #241: pass current per-thread stack/CR3/TSS, PIT-driven timeout, live cancellation, capability close/revocation, stale-handle rejection, dual-process isolation, fault containment and complete reclamation on pc/q35; host/no_std/lint/full matrix is queued.
3. Complete K4-SMP and K4-DEV runtime acceptance: cross-CPU process/thread teardown, AP offline/recovery, device/MMIO/IRQ ownership and DMA/IOMMU policy where supported.
4. Deliver at least one independently running user-space service with capability-limited IPC and safe termination/revocation.
5. Implement K5 verified-boot cryptography, key lifecycle, anti-rollback storage, durable recovery and reproducible release evidence only after K3/K4 prerequisites are accepted.
6. Audit remaining B/C/D/F/G/H/I/U/GUARDIAN and non-kernel roadmaps against current mainline source/tests; append exact records and dependencies.
7. Reconcile the missing authoritative 72-roadmap catalog. Do not claim the 72-roadmap program is fully inspected until every source roadmap has a unique ID and a recorded status.

## 8. Protected architecture rules

- Keep EUK an original Rust `no_std` x86-64 kernel.
- Do not introduce a Serenity kernel dependency or replace EUK with OMNI-Kernel.
- Do not overwrite `Kernel/`, add prohibited Cargo manifests or change the default boot path prematurely.
- Keep experimental runtime activation opt-in until the owning acceptance gate passes.
- Preserve the existing Python build/test infrastructure and fail-closed security checks.
- Store project documentation in `EXILE-OS-DOCUMENTATION`, not the code repository.
- Do not merge implementation PRs without explicit owner authorization.

## 9. Current audit limitations

This register is a current-mainline snapshot, not a final completion report. Code main is `2b479424c05dbd6feea4eeaf1427abcb64f762de`; documentation main is `9309f2c81f50bdec8ee481d01cefb9b538aa4c6b`. PRs #220 and #222 are merged. PR #220's K5 release-readiness, K2-MEM, K4 integration, host, source/dependency, full validation, SMP/QEMU, J3 and Guardian/J-series checks passed; current-main native x86-64 build passed in run 49255007063. K2-MEM active-root E3 pc/q35 and inactive-root fault-sweep evidence is on main. The K2 trap/scheduler pc/q35 matrix passed in run 49243096680; PR #242 refreshes manifests to current main and reruns it. PRs #225, #226 and #235 are merged, but their combined K3 implementation still has not passed the K3 audit/lint/runtime acceptance gates. PR #241 is the current combined K3 draft: PIT timer-driven D6 timeout expiry, live CANCEL-right transfer/cancellation, IpcClose=12/EBADF stale-handle rejection, negative-rights coverage and 32-cycle reclamation stress; all current K3 pc/q35, host/no_std, lint and broad regression checks are queued. PRs #236–#240 were closed unmerged as intermediate candidates superseded by #241; their branches are retained. PR #242 is an open draft for post-merge formatting and baseline repair. K4 SMP QEMU evidence is distinct from physical hardware and cross-CPU process teardown acceptance. PRs #192/#193 were closed unmerged; #192 was replaced by merged #195, and #220 subsequently completed active-root E3 acceptance. PR #196, #190 and backup PRs #187/#188 remain closed unmerged. The authoritative 72-roadmap source catalog remains a scope blocker.
