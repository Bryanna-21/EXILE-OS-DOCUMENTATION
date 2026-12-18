# Nebula Kernel — Phase 3: Trap, Syscall, Process and IPC Contracts

**Status:** Source-level reconciliation only. No runtime implementation was migrated, and no QEMU or physical-hardware acceptance is claimed.

**Main repository baseline:** `3ff4d66ed7ff266c0f9b9ad25188638fa27faf90`

**Machine-readable record:** `Nebula-Kernel/PHASE-3-TRAP-PROCESS-IPC-CONTRACTS.json` in `Bryanna-21/EXILE-OS`.

## 1. Traps and interrupts

EUK `traps.rs` builds a complete 256-vector IDT, validates completeness before load, classifies exceptions and emits bounded reports. Its source explicitly separates host-tested construction/reporting and assembly stubs from privileged `lidt`/BSP initialization, which still requires emulator validation.

OMNI Batch 8 has a 256-entry IDT/trap-frame model, error-code classification, IST selection and ISR assembly integration. Its boot image is explicitly single-CPU.

**Provisional direction:** retain EUK's lifecycle/reporting model as the candidate; compare OMNI's frame layout and ISR checks before adopting any assembly or frame code. Nebula must have one canonical TrapFrame, one vector/IST policy, one EOI/controller policy and per-CPU IDT/TSS lifecycle. Do not claim privileged paths are accepted from host tests.

## 2. Syscall ABI and entry

OMNI Batch 7 is actively used by Batch 8's ring-3 path. Its syscall frame uses RAX for number/result and RDI, RSI, RDX, R10, R8 and R9 for arguments. It validates the full-width number, derives caller identity from scheduler state, validates user return RIP/RSP and sanitizes RFLAGS.

EUK D5 usermode documents the same register argument convention, negative errno-style results, user pointer/page-permission validation, bounce-buffer copies and user-fault classification. Its bare-metal SYSCALL/SYSRET entry and MSR operations are not executed by host tests; per-CPU entry state remains a separate K4 integration requirement. The architecture-neutral syscall registry is not a substitute for an x86 entry path.

**Provisional direction:** use the EUK D5/K3 entry and validation architecture as the candidate boundary while retaining OMNI's active frame hardening and ring-3 behavior as conformance requirements. Resolve syscall-number collisions and status translation before any ABI change. No renumbering is part of Phase 3.

## 3. Process lifecycle

EUK D5 models processes as owners of address spaces, threads, TLS and limits. Its lifecycle includes Exiting, Zombie and parent collection; thread stacks and address spaces are reclaimed only after switch completion and when the address space is inactive. D5 documents single-CPU serialization, so its SMP runtime acceptance is not assumed.

OMNI Batch 8 validates and transactionally loads ELF images before publication. Its process table tracks parent, address-space ID, scheduler thread, exit status and resource reclamation. It uses a distinct fixed-capacity PID model from EUK's process identity.

**Required unification:** one process identity and generation policy; one process-to-address-space/thread ownership relation; atomic publication; and one teardown protocol that waits for threads, active roots and owned resources to be safely reclaimed.

## 4. Capabilities and IPC

EUK D6 owns object, capability, per-process handle, channel, endpoint and wait state. Its capability model enforces rights-subset derivation, generation-checked stale-handle rejection and revocation. Transfer is staged and delivered transactionally; blocking waits integrate with scheduler/synchronization state and explicitly prevent lost wakeups, forward unconsumed wakeups and handle cancellation/timeouts.

OMNI Batch 11 provides bounded channel queues, generation-bearing handles, per-space capability tables, rights checks, cancellation and deadline-aware blocking send/receive. Its syscall layer exposes IPC and service-directory calls through the Batch 10 ABI, and the Batch 8 runtime imports this path in the relevant build variant.

**Provisional direction:** use EUK D5/D6/K3 as the candidate process/capability/IPC architecture. Preserve OMNI's active ELF publication, bounded queue, cancellation/deadline and service syscall coverage. Reconcile handle encoding, wire format, syscall numbering, queue limits, lock ordering, error translation and service lifecycle before migration.

## 5. Phase 3 exit gates

- One canonical trap-frame and syscall-frame layout, checked against actual assembly offsets.
- A versioned syscall-number and error/status mapping with no lossy conversion.
- One process identity/ownership and publication/teardown contract.
- One capability handle/rights/revocation and IPC wire contract.
- Host tests execute real existing host-testable logic; no mock is presented as kernel behavior.
- Privileged instructions and hardware-dependent paths remain separately gated for QEMU and physical hardware.
- Existing audits and verification scripts remain unchanged and must continue to pass.

## 6. Explicitly not authorized

- Rewriting trap or syscall assembly.
- Renumbering the syscall ABI.
- Deleting either process, capability or IPC implementation.
- Changing the default boot path or renaming/deleting either source tree.
- Claiming QEMU or physical-hardware acceptance from source review or host tests.

The next safe step is a conformance suite that exercises existing implementations and assembly frame contracts before selecting any runtime migration slice.
