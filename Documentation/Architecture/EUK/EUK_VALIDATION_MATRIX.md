# EUK cross-subsystem validation and evidence matrix

**Status:** Acceptance framework. A row is not passed until its evidence identifies the exact commit, command, environment, result, and limitations.

## 1. Evidence classes

| Class | What it proves | What it does not prove |
|---|---|---|
| Static audit | Source structure, ownership boundaries, forbidden patterns, manifest consistency | Compilation or runtime behavior |
| Host tests | Deterministic model logic and host unit behavior | Privileged CPU behavior or hardware isolation |
| no_std compile | Selected modules compile without the standard library under stated target/configuration | Link correctness, boot, or runtime integration |
| Native kernel build | Image builds with stated toolchain and target | Successful boot |
| QEMU boot | Image reaches a stated boot milestone in a stated VM | Physical hardware compatibility |
| QEMU runtime test | Specific runtime behavior under stated virtual devices/CPU count | Untested hardware or firmware combinations |
| Hardware test | Behavior on an identified physical platform and firmware | General compatibility with all platforms |
| Security review | Threat-model and implementation review within stated scope | Absence of all vulnerabilities |

A configured workflow is not a test result. A workflow run must be green on the candidate commit.

## 2. Required evidence record

Each acceptance record includes repository and full commit SHA; branch and PR; toolchain versions and target triple; exact command and flags; host OS or QEMU version and machine configuration; test name and count; exit status; artifact/log location and digest; known exclusions; reviewer and review date for manual acceptance.

Evidence from a different commit is not reusable unless the tested tree is proven identical.

## 3. Subsystem acceptance matrix

| Subsystem | Static/host evidence | Build evidence | Runtime evidence | Gate |
|---|---|---|---|---|
| K2 memory | ownership, rollback, W^X, guard, exhaustion and reclamation tests | no_std and kernel build | QEMU mapping faults, teardown and leak checks | K3 prerequisite |
| K2 traps | exception table and controller-policy tests | no_std and kernel build | QEMU exception matrix, timer IRQ, EOI, no triple fault | K3 ABI prerequisite |
| K2 scheduler | state, lock and context model tests | no_std and kernel build | QEMU preemption, block/wake, context and FPU tests | K3 prerequisite |
| K3 processes | lifecycle, ELF validation, ownership and rollback tests | no_std and kernel build | real ring-3 process, exit and fault isolation | K4 prerequisite |
| K3 syscall/IPC | ABI, copyin/out, capability, malformed-input and IPC lifecycle tests | no_std and kernel build | real user syscall, IPC block/wake/cancel/teardown | K4 device prerequisite |
| K4 SMP | CPU lifecycle, IPI, lock ordering and shootdown model tests | no_std and SMP image | multi-vCPU stress, CPU offline, TLB and teardown races | SMP acceptance |
| K4 devices | admission, MMIO/IRQ/DMA ownership and revocation tests | no_std and device integration build | QEMU device tests; IOMMU or trusted-device exclusion | driver acceptance |
| J4/J5 interrupts | MADT parser and routing-policy negative tests | no_std and kernel build | QEMU ACPI/APIC routing and supported hardware | hardware gate |
| K5 boot trust | signature, key, manifest and rollback-policy tests | reproducible signed artifacts | authenticated boot, anti-rollback and power-loss recovery | release gate |
| User-space services | protocol conformance, supervisor state machine and restart tests | userland build | process isolation, service crash and capability revocation | OS service gate |

## 4. Fail-closed release rules

- Any failed required workflow blocks merge.
- Any unexecuted required runtime test remains NOT RUN, not PASS.
- Unsupported hardware is explicitly excluded from supported-platform claims.
- A trusted-DMA exception narrows the security claim; it does not count as IOMMU isolation.
- Release authorization remains false while mandatory K5 evidence is absent.
- Documentation validation does not validate kernel code.

## 5. Change control

When an implementation changes an invariant or ABI, update the owning subsystem contract and machine-readable matrix in the same review. Record compatibility impact and migration requirements. Do not change a contract retrospectively to make an implementation appear compliant.