# EUK service supervision contract

**Status:** Proposed user-space contract. No service manager implementation is claimed.

## 1. Responsibility boundary

The service supervisor is a user-space policy and lifecycle component. It requests operations through the kernel's versioned syscall, capability, and IPC interfaces. It does not implement process isolation, memory protection, scheduling, privilege transitions, or device access; those remain kernel responsibilities.

The supervisor is not an ambiently privileged universal service. Its authority is limited to process-management and service-control capabilities explicitly delegated by trusted bootstrap policy.

## 2. Service identity

A service instance is identified by a supervisor-issued, non-reusable instance identifier and verified executable identity:

- canonical service name;
- executable digest and version;
- manifest/schema version;
- requested and granted capability sets;
- instance generation;
- lifecycle state and dependency set;
- restart and health policies.

Names are discovery labels, not security principals. Authorization uses kernel-enforced process identity and generation-checked handles, never a caller-supplied service name.

## 3. Lifecycle state machine

    DISCOVERED -> VERIFIED -> AUTHORIZED -> STARTING -> READY
                      |            |          |
                      v            v          v
                   REJECTED      FAILED    STOPPING -> STOPPED

Discovery does not imply trust. Verification checks executable digest, signature policy, version constraints, and manifest structure. Authorization grants only the intersection of requested permissions, administrator policy, and capabilities the kernel can enforce.

STARTING is not READY. A service becomes READY only after a bounded readiness handshake. A timeout or malformed handshake transitions to FAILED and triggers cleanup. STOPPING first revokes new-work admission, then requests graceful shutdown. Forced termination is followed by capability revocation and resource cleanup.

Invalid state transitions fail closed.

## 4. Dependency ordering

Dependencies form a directed graph. Startup is allowed only when the transitive dependency closure is verified and acyclic. Cycles are rejected with a diagnostic path. The supervisor owns authoritative readiness state; a service cannot assert that its dependencies are ready.

Shutdown uses reverse dependency order. If a dependency fails, dependents enter a declared degraded, restart, or stop policy. No service silently continues with a required dependency absent.

## 5. Restart and crash policy

Restart policy is bounded by maximum attempts in a time window, exponential backoff, a maximum delay, and crash-loop quarantine. Clean exit, startup failure, runtime crash, and policy termination are distinct outcomes.

Restart creates a new process identity and generation. Old capabilities and IPC endpoints are revoked; they are never inherited by the replacement. Persistent state is reopened through newly authorized handles.

A repeatedly crashing service is quarantined rather than restarted indefinitely. Critical-service failure escalates according to boot policy and must not trigger an uncontrolled restart storm.

## 6. Readiness, health, and audit

Readiness means the service can accept its documented protocol, not merely that its process exists. Health checks are bounded, authenticated, rate-limited, and side-effect free where possible. Health policy cannot grant authority or bypass capability checks.

Each lifecycle transition records a monotonic sequence, service identity, instance generation, previous and new state, reason code, and supervisor decision. Logs must not contain secrets, signing keys, raw capability values, or untrusted payloads. The audit channel must not deadlock startup or teardown.

## 7. Security invariants

- No ambient supervisor authority is inherited by child services.
- No permission is granted solely because it appears in a manifest.
- Every resource is scoped to an instance generation.
- A dead or replaced process cannot use stale handles.
- Restart never resurrects old IPC messages or in-flight authority.
- Resource cleanup completes before a replacement becomes READY.
- Supervisor failure uses a separately defined trusted bootstrap recovery path.

## 8. Kernel prerequisites and acceptance

This contract depends on real K3 process ownership, address-space isolation, syscall validation, capabilities, and IPC; K2 scheduling and safe teardown; and K4 device boundaries for driver services.

Acceptance tests must cover dependency cycles, deterministic startup/shutdown order, invalid transitions, readiness timeout, malformed handshake, crash-loop quarantine, restart identity rotation, stale capability rejection, revocation ordering, and supervisor crash recovery.

Until these prerequisites are integrated and validated, this remains a design contract.