# EXILE-OS master implementation register — discovery baseline

**Status:** Initial verified register; discovery is incomplete.  
**Code repository:** `Bryanna-21/EXILE-OS`  
**Code baseline inspected:** `f5e96df6eb381ad7cf3bdc9fbe02bc83122b287f` (`main`)  
**Documentation baseline inspected:** `0963320ca64af51633741a842cca73b1eb8a9c83` (`main`)  
**Date:** 2026-12-13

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
| K2-MEM — memory ownership and protection | K1 | H1/H2 ownership, U2/U3 integration, F4 address-space layer, rollback/W^X/guard tests; `K2_MEMORY_ACCEPTANCE.md` | **PARTIALLY IMPLEMENTED** | Host/model evidence and opt-in U2/U3 QEMU path exist; PR #193 adds an E3 hardware-backed inactive-root QEMU stage, with CI queued and acceptance pending | Verify combined ownership/reclamation, live mapping lifecycle and leak-free teardown on the current mainline commit |
| K2-TRAP — traps and interrupt foundation | K2-MEM | Existing GDT/IDT/trap, PIC/PIT and K2 MMIO paths; `K2_RUNTIME_INTEGRATION.md` | **PARTIALLY IMPLEMENTED** | Explicit opt-in runtime paths; APIC/IOAPIC route programming is not established | Complete exception matrix, timer delivery, IRQ-safe teardown and controller-specific runtime evidence |
| K2-SCHED — scheduling and preemption | K2-TRAP | Existing scheduler/context-switch path and `--k2-sched` integration | **PARTIALLY IMPLEMENTED** | Single-BSP opt-in scheduler/QEMU path; no SMP scheduling claim | Prove preemption, block/wake, FPU preservation and safe reclamation on current mainline |
| K3-PROC / K3-ABI — process, privilege, syscall and IPC runtime | K2-MEM, K2-SCHED, K2-TRAP | D5 process/address-space owners; G4 ELF; B3/B4 IPC; D6 capabilities; G5 caller binding and user-copy/return validation; `K3_MANIFEST.json` | **PARTIALLY IMPLEMENTED** | Mainline has an opt-in single static-ELF ring-3/SYSCALL smoke path, including unknown-syscall rejection (PR #180 merged). It is not full multi-process acceptance. PR #180 adds an unknown-syscall `-ENOSYS` QEMU test and awaits CI | Two-process live CR3 isolation; user-origin write; IPC transfer/block/wake/teardown from real user callers; user-fault containment; process/resource reclamation |
| K4-SMP — multicore runtime | K2-SCHED, K3-PROC | Existing `src/smp/` owners; K4 adapter integration from PR #178 is merged | **PARTIALLY IMPLEMENTED** | AP startup, IPI, remote shootdown and cross-CPU teardown have not been accepted by current commit-bound multi-vCPU evidence | AP online/offline, per-CPU scheduler, IRQ-safe locks, IPI acknowledgement, live TLB shootdown, CPU-offline races, cross-CPU reclamation and 1/2/4-vCPU QEMU evidence |
| K4-DEV — device and driver boundary | K2-TRAP, K3-ABI | I1/J1–J5 resource contracts; J5-to-J4 read-only firmware candidate bridge from PR #181 is merged; K4 device admission/MMIO/DMA/driver-service policy adapters | **PARTIALLY IMPLEMENTED** | Policy and compile boundaries only; no complete driver process, real MMIO/IRQ programming, bus-mastering or IOMMU backend | Process-bound device capabilities, MMIO/IRQ/DMA lifecycle, IOMMU or explicit trusted-device policy, driver crash containment and revocation tests |
| K5-REL — boot trust, recovery and release | K3-ABI, K4-SMP, K4-DEV | K5 recovery-policy primitives and manifest | **PARTIALLY IMPLEMENTED** | Opt-in compile only; not wired into boot | Cryptographic verifier, trust-root provisioning, key enrollment/revocation, anti-rollback backend, durable crash/update storage, power-loss recovery and signed release acceptance remain absent |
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
| [#193](https://github.com/Bryanna-21/EXILE-OS/pull/193) | K2-MEM E3 QEMU acceptance extension | Open draft, CI queued | Adds QEMU execution of E3 map/protect/unmap/teardown/fault-sweep on a real inactive page-table root; no CR3 activation or SMP claim |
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

1. Validate PR #193's E3 inactive-root QEMU stage, existing H2/U2/U3 regressions, and full repository checks. Keep K2-MEM acceptance pending until the QEMU stages actually pass.
2. Complete K2-TRAP/K2-SCHED runtime acceptance on `pc` and `q35`, including exception/fault coverage, APIC/IOAPIC/HPET operations, timer preemption, IRQ-safe transitions and FPU/SSE isolation.
3. Complete K3 multi-process isolation: two ring-3 processes, live CR3 switching, validated user syscalls, capability boundaries, real IPC transfer/block/wake, fault containment and complete cleanup.
4. Complete K4-SMP and K4-DEV runtime acceptance: AP lifecycle, per-CPU scheduling, IPI/TLB acknowledgements, concurrent teardown, device/MMIO/IRQ ownership and DMA/IOMMU policy where supported.
5. Deliver at least one independently running user-space service with capability-limited IPC and safe termination/revocation.
6. Implement K5 verified-boot cryptography, key lifecycle, anti-rollback storage, durable recovery and reproducible release evidence only after K3/K4 prerequisites are accepted.
7. Audit remaining B/C/D/F/G/H/I/U/GUARDIAN and non-kernel roadmaps against current mainline source/tests; append exact records and dependencies.
8. Reconcile the missing authoritative 72-roadmap catalog. Do not claim the 72-roadmap program is fully inspected until every source roadmap has a unique ID and a recorded status.

## 8. Protected architecture rules

- Keep EUK an original Rust `no_std` x86-64 kernel.
- Do not introduce a Serenity kernel dependency or replace EUK with OMNI-Kernel.
- Do not overwrite `Kernel/`, add prohibited Cargo manifests or change the default boot path prematurely.
- Keep experimental runtime activation opt-in until the owning acceptance gate passes.
- Preserve the existing Python build/test infrastructure and fail-closed security checks.
- Store project documentation in `EXILE-OS-DOCUMENTATION`, not the code repository.
- Do not merge implementation PRs without explicit owner authorization.

## 9. Current audit limitations

This is an initial discovery register, not a final completion report. Several old documentation records are proposals, drafts or tied to earlier baselines. Their claims are not automatically promoted to current status. PRs #178, #180 and #181 have since merged. PR #193 is open draft and its workflows were queued at this snapshot; no new host-test, no_std, QEMU or physical-hardware pass is claimed here. PR #190 and backup PRs #187/#188 were closed unmerged; main was unchanged by those closures. The authoritative 72-roadmap source catalog remains the principal scope blocker.
