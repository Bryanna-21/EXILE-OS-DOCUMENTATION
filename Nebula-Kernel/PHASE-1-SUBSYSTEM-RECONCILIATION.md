# Nebula Kernel — Phase 1 Subsystem Reconciliation

**Status:** Source-level reconciliation in progress  
**EXILE-OS baseline:** `d26f5147ccad7bd8b08e2f855e8fad8c97fe7009`  
**Implementation branch:** `nebula/phase-1-subsystem-reconciliation-2026-12-18`

## Objective

Consolidate the Exile Universal Kernel and OMNI kernel work into exactly one kernel named **Nebula Kernel**. EXILE-OS remains the operating system.

This is a consolidation of capabilities and execution paths, not a directory concatenation and not a decision to discard either implementation.

## Verified repository state

- `ExileKernel/` contains 986 tracked files.
- `OMNI-Kernel/` contains 205 tracked files.
- Root `CMakeLists.txt` builds `OMNI-Kernel/build.sh` as the default target.
- `OMNI-Kernel/build.sh` delegates to Batch 8 and defaults to the ring-3 variant.
- Batch 8 depends on Batch 7 for scheduler/context-switch/syscall foundations and links the Batch 10/11 integration libraries in the boot runtime.
- The OMNI Batches 2–6 Zig projects and Batches 7–11 Rust projects remain distinct projects; they do not yet form one unified kernel.
- `ExileKernel/scripts/build.py` independently builds the Exile kernel and exposes numerous opt-in runtime profiles.
- The two source trees still produce independent kernel build products. No shared Nebula build graph exists.

## Subsystem comparison

| Subsystem | OMNI implementation | Exile Universal Kernel implementation | Phase 1 disposition |
|---|---|---|---|
| Boot | Batch 8 is the current default CMake boot image; its runtime is explicitly single-CPU. | Multiboot path validates handoff, initializes early physical memory, transfers frames to the persistent allocator, initializes heap; UEFI is opt-in. | OMNI is the current executable boot-image candidate, not the final design. Reconcile boot contract and memory initialization before replacement. |
| Scheduler/context | Batch 7 has real x86-64 context-switch assembly and a uniprocessor scheduler with generation-checked IDs and lost-wakeup protection. | Scheduler/dispatcher, guarded per-thread stacks, FPU state and K4 SMP adapters. K3 runtime remains BSP-scheduled; AP process execution and teardown are not proven. | **Unresolved.** Compare context ABI, blocking protocol, state model, FPU, stack, IRQ/preemption and SMP semantics. |
| Memory/address spaces | Batch 8 bitmap frame allocator and page-table Mapper used by its bootable process path. | H1 sole physical frame allocator; H2 ownership/lifecycle; heap; E3/D5 VM and address-space ownership/teardown foundations. | **Unresolved.** Compare ownership, mapping transactions, permissions, rollback, teardown and TLB shootdown. Do not introduce a third allocator. |
| Interrupts/traps/syscalls | Batch 8 GDT/TSS/IDT, timer, trap frame and active SYSCALL integration with Batch 7. | GDT/TSS, traps, IRQ lifecycle J1–J5, U4 high-half fault handling and K3 syscall/runtime integration. Hardware paths remain gated in places. | **Unresolved.** Reconcile frame layouts, vector/EOI ownership, APIC routing, IST/TSS, syscall MSRs and per-CPU entry stacks. |
| Process/IPC/services | Batch 8 ring-3 process path, native child spawning and B18 bounded static service supervision; Batch 11 API surface is not fully exposed as native syscalls. | D5/D6/K3/K-SERVICE process/address-space, capability IPC and static two-process echo fixture. Generic service ABI/startup/restart remains incomplete. | **Complementary, not unified.** Define one process identity, capability handle and IPC wire ABI before migration. |
| SMP/devices | Current Batch 8 runtime is single-CPU. | K4 has pc/q35 multi-vCPU QEMU evidence for scheduler adapters and remote TLB acknowledgements. AP offline/recovery, cross-CPU process teardown, full hardware IRQ/DMA/IOMMU and physical hardware acceptance remain pending. | Preserve and integrate Exile's broader foundations after interface reconciliation; do not overstate acceptance. |
| Secure boot/release | B19 checks build outputs and QEMU boot matrix, not cryptographic trust. | K5 explicitly lacks cryptographic image authentication, durable monotonic rollback backend and reproducible release proof; `release_authorized=false`. | Neither kernel currently supplies production secure boot. K5 requirements remain release blockers. |

## Decisions deliberately not made

1. Neither OMNI nor Exile has been declared the overall winner.
2. No scheduler, allocator, process manager, IPC implementation, or memory manager has been approved for deletion.
3. No source tree has been renamed or deleted.
4. The default boot path has not been changed.
5. No QEMU or hardware result is claimed by this source-level audit.

## Required interface decisions

Before subsystem migration, define and review:

- Scheduler state machine, thread identity/generation, blocking/wakeup/cancellation, context-switch ABI, FPU ownership and CPU ownership.
- Physical frame ownership, allocator contract, address-space root lifecycle, mapping transactions, permissions and remote TLB invalidation.
- Trap-frame layout, exception/IRQ dispatch, vector ownership, EOI policy, TSS/IST and per-CPU entry stack contract.
- Syscall ABI, user-return validation, syscall stack/CR3 transition and authorization.
- Process identity, capability handle semantics, IPC message format, endpoint lifecycle and service supervision.
- Single boot contract, build graph, image layout and test/evidence matrix.

## Phase 1 exit gates

- Complete interface-level comparison of the systems above.
- Define one canonical Nebula internal interface per subsystem without creating parallel owners.
- Record source ownership and migration order, with tests that prove preserved behavior.
- Integrate the first subsystem into a no_std build and QEMU path on the feature branch.
- Keep host, no_std, QEMU and physical-hardware evidence clearly distinguished.

## Safety rules

- Work on feature branches; keep `main` untouched until the implementation is complete and reviewed.
- Preserve existing tests and audits. Do not weaken a failing gate to make the branch green.
- No mock implementations or invented cryptographic mechanisms.
- Do not remove either source tree until its capabilities have a reviewed destination and regression evidence.
- Keep EXILE-OS documentation in this documentation repository; implementation remains in `Bryanna-21/EXILE-OS`.

The machine-readable implementation register is maintained at `Nebula-Kernel/CONSOLIDATION.json` in the EXILE-OS repository.
