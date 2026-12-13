# Trust Boundaries

1. Firmware/bootloader → kernel: handoff data is untrusted until validated; host evidence does not attest firmware.
2. Kernel → policy engine: bind verified subject, operation, resource and execution context at the enforcement point.
3. Kernel → device/DMA: software authorization does not replace IOMMU configuration or hardware validation.
4. Process → service/IPC: message bounds, endpoint identity and capabilities must be enforced by the real transport.
5. Network → firewall: packet bytes are hostile; validate lengths and route all traffic through policy.
6. Operator → control plane: administrative actions require authenticated identity, authorization, audit and replay-safe transitions.
7. Build/CI → release evidence: evidence applies only to the exact commit and workflow configuration.

A boundary is not closed merely because a data type or API exists. Test the production caller and denial path.
