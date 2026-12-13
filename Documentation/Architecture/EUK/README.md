# EUK architecture and user-space foundation

**Status:** Proposed architecture contracts. These documents are not evidence that the described runtime exists.

## Scope and existing authorities

This directory complements the kernel milestone records. It does not replace them.

- Kernel architecture: [source-tree architecture](../../../source-tree/ExileKernel/docs/ARCHITECTURE.md)
- K3 process and user execution: [K3 contract and prerequisites](../../../source-tree/ExileKernel/docs/K3_USER_EXECUTION.md)
- K4 multicore and devices: [K4 integration boundaries](../../../source-tree/ExileKernel/docs/K4_HARDWARE_MULTICORE.md)
- Existing capability and IPC semantics: [IPC capabilities](../../../source-tree/ExileKernel/docs/IPC_CAPABILITIES.md)
- Existing non-kernel architecture: [non-kernel system architecture](../NON_KERNEL_SYSTEM_ARCHITECTURE.md)
- Existing boot trust implementation boundary: [BootIntegrity](../../BootIntegrity.md)

## Documents

1. [Service supervision](EUK_SERVICE_SUPERVISION.md)
2. [User-space service protocol](EUK_SERVICE_PROTOCOL.md)
3. [Driver service boundary](EUK_DRIVER_SERVICE_CONTRACT.md)
4. [Process and execution contract](EUK_EXECUTION_CONTRACT.md)
5. [Boot trust and update chain](EUK_BOOT_TRUST_CHAIN.md)
6. [Validation and evidence matrix](EUK_VALIDATION_MATRIX.md)
7. [Machine-readable contract matrix](EUK_CONTRACT_MATRIX.json)

## Status vocabulary

- **Implemented:** source implementation exists; this does not imply runtime activation.
- **Integrated:** connected to its intended runtime path.
- **Validated:** the stated test or evidence has actually been executed and recorded.
- **Proposed:** target design only.
- **Blocked:** a dependency or required evidence is absent.

Never promote a status based on a document, manifest, host test, or configured workflow alone. Evidence must match the claim.