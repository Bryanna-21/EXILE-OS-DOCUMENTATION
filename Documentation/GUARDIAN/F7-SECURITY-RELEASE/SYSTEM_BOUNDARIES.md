# System Boundaries

GUARDIAN is an independent Rust `no_std` subsystem within ExileKernel; it is not the legacy `Kernel/` tree.

F6 preserved these boundaries:
- No edits to legacy `Kernel/`.
- No activation from the default boot path.
- No F6 runtime kernel module.
- No changes to frame ownership, allocator, address-space, DMA or device contracts.
- F5 remains explicitly opt-in.

This dossier belongs in EXILE-OS-DOCUMENTATION. It is not source code and must not be copied into EXILE-OS as a substitute for implementation.
