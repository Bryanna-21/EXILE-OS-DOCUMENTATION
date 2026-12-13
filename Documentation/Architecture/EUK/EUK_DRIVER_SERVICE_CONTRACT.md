# EUK driver service contract

**Status:** Proposed isolation contract. Arbitrary drivers are not claimed to be safely runnable in user space today.

## 1. Trust boundary

A driver service is an isolated process with narrowly delegated access to one device and its required resources. The kernel owns address-space isolation, interrupt delivery, DMA/IOMMU enforcement, and revocation. The service supervisor owns policy and lifecycle. The driver owns device-specific protocol logic.

A driver receives no unrestricted physical memory, unrestricted port I/O, arbitrary MMIO mapping, or global interrupt authority.

## 2. Admission record

Before launch, the device manager constructs a bounded admission record containing:

- stable device identity and generation;
- compatible device/class identifiers;
- assigned MMIO ranges and permitted access widths;
- assigned interrupt source and trigger/polarity policy;
- DMA mode and buffer constraints;
- required IOMMU domain, or explicit trusted-device classification;
- driver image digest and version;
- requested capabilities and timeout/recovery policy.

The driver cannot enlarge this record. Firmware identifiers are untrusted input and must be checked against platform topology and resource-conflict rules.

## 3. Resource classes

### MMIO

Mappings are page-aligned, range-checked, non-overlapping with protected kernel/firmware regions, and limited to the smallest required aperture. Cacheability and access width are device-specific. Device memory is never made executable.

### Interrupts

An interrupt capability authorizes only the assigned source. The kernel validates registration and masks or quarantines a misbehaving source according to policy. EOI handling remains kernel-owned. The driver receives bounded notifications and cannot issue arbitrary controller commands.

### DMA

DMA buffers have explicit owner, direction, size, lifetime, and device association. The manager prevents use-after-free while DMA is in flight. Untrusted DMA-capable devices require a configured and validated IOMMU domain. Without one, the device is marked trusted and excluded from the untrusted-DMA isolation claim. An undocumented fallback is prohibited.

## 4. Lifecycle and safe teardown

The lifecycle is DISCOVERED, QUARANTINED, ADMITTED, STARTING, ACTIVE, QUIESCING, REVOKING, RECLAIMING, STOPPED.

Before reclamation, the manager must establish that new requests are denied; interrupts are masked or safely redirected; outstanding work is drained or cancelled; DMA is stopped and completion established; IOMMU mappings are removed and invalidations completed; capabilities are revoked; the process is quiescent; and ownership can safely be returned.

If quiescence cannot be proven, resources remain quarantined. Leaking a bounded resource is safer than reclaiming memory still reachable by a device.

## 5. Fault containment and hot removal

A driver crash, timeout, malformed response, interrupt storm, or reset failure must not crash the kernel. The manager quarantines the device, revokes capabilities, and records the failure.

Restart uses a new process identity and resource generation; old messages and handles are invalid. A device is not restarted if DMA or interrupt quiescence is uncertain.

Hot removal is a teardown transaction: block new opens, stop queues, quiesce DMA, mask interrupts, revoke resources, then release mappings and memory. If hardware provides no safe quiescence mechanism, the device remains offline and resources remain reserved.

## 6. Required tests and readiness gate

Tests reject overlapping/protected MMIO, forged device identities, stale generations, unassigned IRQs, invalid trigger policy, interrupt storms, invalid DMA bounds/direction, and premature DMA reclamation. They verify IOMMU invalidation before reclamation, explicit trusted-DMA exclusions, and containment of crash, timeout, reset failure, and hot removal.

Readiness requires K3 process isolation and capabilities, K2 interrupt and teardown guarantees, and K4 device ownership/SMP synchronization. A user-space process wrapper alone is not driver isolation.