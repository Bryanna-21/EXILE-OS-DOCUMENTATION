# EUK process and execution contract

**Status:** Architecture contract aligned to the existing K3 integration record. It introduces no competing process or scheduler implementation.

## 1. Ownership model

A process owns an address space, capability namespace, IPC endpoints, and zero or more threads. A thread belongs to exactly one process and owns its kernel execution context, user context, scheduling state, and thread-local state. Kernel objects carry generation-checked identities; slot reuse must not revive stale references.

The kernel is authoritative for ownership. User-supplied process IDs, handles, pointers, and status fields are never proof of ownership.

## 2. Transactional creation

Process creation is transactional:

1. reserve a process identity and generation;
2. create a process-owned address space;
3. create a capability namespace with bounded quotas;
4. validate and load the executable image;
5. establish user mappings with W^X and unmapped guards;
6. construct a bounded initial user stack and ABI state;
7. create the first thread and kernel stack;
8. validate the initial privilege-return frame;
9. publish the process only after all prior steps succeed.

Failure at any step rolls back in reverse order. A partially initialized process is never visible or runnable.

## 3. Execution and context switching

A context switch is an architecture-controlled transaction. The scheduler selects a runnable thread; the architecture layer saves outgoing state, validates incoming ownership and stack, switches address-space state when required, updates privilege-entry stack state, restores extended processor state under the CPU feature policy, and transfers control.

Interrupt state and preemption accounting remain balanced on every path. Failed validation cannot switch to an untrusted stack or address space.

## 4. User boundary

The user boundary includes syscall entry, exception entry, interrupt return, and initial ring-3 entry. Every return frame is checked for canonical addresses, permitted selectors, flags, stack bounds, and executable entry mapping. User pointers are copied through checked operations; kernel code never directly dereferences an untrusted user pointer.

User faults are attributed to the owning process/thread. The kernel records bounded diagnostics, terminates or contains the offending context, and preserves unrelated processes when safe.

## 5. Blocking and wakeup

Blocking operations record a wait reason and object generation. Wakeup verifies that the wait record belongs to the current thread generation. Cancellation, timeout, object closure, and process exit have explicit terminal results. A thread cannot be simultaneously runnable and blocked.

## 6. Termination and reclamation

Thread exit removes the thread from scheduling and wait structures, revokes thread-scoped authority, quiesces CPU execution, and releases the kernel stack only after no CPU can still use it.

Process exit stops new thread creation and IPC admission, terminates all threads, revokes capabilities, closes IPC objects, deactivates the address space, completes required TLB shootdowns, and only then reclaims mappings and frames. Zombie status is retained separately from reclaimed execution resources until collected.

## 7. Invariants

- One authoritative owner for every live resource.
- No writable-executable user mapping.
- No user mapping of kernel-private pages.
- No reclamation before CPU and device quiescence.
- No stale handle or generation reuse.
- No return to user mode with an invalid frame.
- No process publication before complete initialization.
- No resource leak on failed creation or exit.
- Host tests are not evidence of a real privilege transition.

## 8. Dependency and evidence

K3 depends on K2 memory ownership/protection, K2 traps, and K2 scheduler/context-switch lifecycle. Full acceptance requires QEMU execution of a real user ELF, syscall round trips, fault isolation, process teardown, and resource reclamation. See the existing K3 source-tree document for detailed acceptance conditions.