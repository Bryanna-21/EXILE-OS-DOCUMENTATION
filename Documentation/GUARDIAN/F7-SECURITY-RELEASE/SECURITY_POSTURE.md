# Security Posture

## Positive properties
- Explicit policy and authorization structures with default-deny intent.
- Bounded data structures and explicit capacity/error paths in critical-path designs.
- Separate phase modules and phase-specific audits/tests.
- Opt-in F5 kernel declaration; no F6 production kernel module.
- Fail-closed F6 validation and read-only workflow permissions.
- Evidence classes distinguish host/no_std from QEMU and hardware.

## Material limitations
- Interfaces are not enforcement until production call sites use them.
- Host tests do not prove interrupt-time, SMP, device, DMA or hardware behaviour.
- No complete live network ingress/egress mediation is established by F6.
- No physical Secure Boot, measured-boot or hardware-root-of-trust claim is established.
- DMA/IOMMU isolation needs platform-specific implementation and validation.
- Lockdown/recovery contracts need operational integration.

No numeric security rating is assigned; a score without a verified coverage method and deployment configuration would be misleading.
