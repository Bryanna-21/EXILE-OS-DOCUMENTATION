# Nebula Kernel — Phase 2: Scheduler and Memory Interface Contracts

**Status:** Source-level reconciliation only. No production implementation was migrated and no runtime or hardware acceptance is claimed.

**Main repository baseline:** `9beecfe01df3bf1dee17d94e9b7f88781aff87c0`

## 1. Scheduler findings

### OMNI Batch 7 / Batch 8

The OMNI scheduler is an explicitly uniprocessor scheduler-context design. Its source documents a sequence-ticket protocol: a thread snapshots a sequence with `prepare_block`, rechecks its condition, then commits blocking only if no wake has intervened. It uses generation-checked `ThreadId` values, interrupt-masked locking, and block/wake/timeout/kill transitions. Batch 8 imports and runs this scheduler.

Its practical advantage is important: this is the scheduler currently used by the Batch 8 executable ring-3 path. Its limitation is equally explicit: the model is single-CPU and cannot simply become Nebula's SMP scheduler.

### Exile Universal Kernel

EUK separates scheduler policy from dispatch. `sched.rs` owns thread state and run queues; `dispatch.rs` coordinates the per-CPU kernel, stack metadata, switch plan, architecture switch, and switch completion. The documented protocol does not reclaim an outgoing stack until the incoming context has completed the transition. It also provides FPU hooks, per-CPU interrupt/preemption handling, remote reschedule IPIs, and a K4 cluster adapter.

The source-level architecture is the stronger canonical candidate for Nebula's per-CPU scheduler. This is not a claim that the entire EUK scheduler is already accepted as a production runtime: the scheduler policy module explicitly distinguishes policy/state from executable integration, and K4 documents that migration is limited to never-run threads. AP process execution, AP offline/recovery, and full runtime acceptance remain open.

### Provisional direction

Use EUK `dispatch::Cluster` as the canonical scheduler architecture candidate. Preserve OMNI's sequence-ticket lost-wakeup semantics as a required conformance case; do not discard that behavior merely because the scheduler implementation differs.

Before migration, define and test: thread identity/generation policy; state transitions; block/wake/timeout/cancel/kill ordering; fairness; context frame ABI; FPU/XSAVE ownership; IRQ/preemption lock ordering; per-CPU ownership and IPI semantics; stack guards and deferred reclamation; AP lifecycle.

## 2. Memory-management findings

### OMNI Batch 8

OMNI Batch 8 uses a fixed two-bitmap allocator over a 1 GiB physical range. Its paging layer provides a useful `PhysMem` abstraction, 4-level x86-64 mapping, NX/W^X checks, user-window isolation, huge-page handling, and a page-table-frame release hook. However, the allocator returns raw physical addresses rather than generation-bearing ownership tokens. The allocator is not internally synchronized, and TLB maintenance is delegated to its caller. Batch 8 is explicitly single-CPU.

### Exile Universal Kernel

EUK H1 provides bounded physical inventory handoff and generation/owner-bearing `FrameToken` allocation records. H2 and E3 layer explicit ownership leases and process-scoped frame sources over that allocator. This gives Nebula a stronger basis for one authoritative physical-frame allocator and auditable address-space ownership.

The important limitation: E3's `TlbInvalidator` explicitly promises local invalidation only. Remote shootdown acknowledgement and cross-CPU teardown/reclamation must be proven through the K4 integration before those paths are treated as production-complete.

### Provisional direction

Retain EUK H1 as the sole physical-frame allocator candidate and H2/E3 as the ownership authority candidate. Reuse OMNI paging algorithms selectively where they add verified behavior, but do not introduce OMNI's bitmap allocator as a second allocator or a competing ownership ledger.

Before migration, define and test: physical inventory/reserved-range handoff; token release and stale-token rejection; page-table-frame ownership; transactional map rollback; W^X/NX and user permissions; huge-page lifecycle; address-space root lifetime; active/inactive root tracking; local invalidation and remote shootdown acknowledgement; cross-CPU teardown.

## 3. First safe integration slice

The first implementation slice should be a **host-side scheduler ABI conformance harness**, not a production scheduler rewrite. It should share contract fixtures and test both implementations without introducing a third scheduler.

Required cases:
- Generation and stale-handle behavior.
- Wake-before-block, wake-during-switch, repeated wake, timeout-versus-wake, and kill-versus-wake.
- Context-frame offsets and stack alignment against both assembly implementations.
- FPU-state ownership and explicit proof that no required state is silently dropped.
- Separate labels for OMNI's single-CPU runtime evidence and EUK's per-CPU/SMP evidence.

All existing audits and assertions remain unchanged. Stop if semantics diverge without an explicit decision, if a test requires weakening an existing assertion, or if mock behavior is being presented as hardware evidence.

## 4. Explicitly not authorized

- Deleting either scheduler or either memory implementation.
- Replacing H1 or introducing a second authoritative allocator.
- Replacing either page-table implementation.
- Renaming or deleting source trees.
- Changing the default boot path.
- Claiming QEMU or physical-hardware acceptance from source review or host tests.

The machine-readable decision record is `Nebula-Kernel/PHASE-2-INTERFACE-CONTRACTS.json` in the main repository.
