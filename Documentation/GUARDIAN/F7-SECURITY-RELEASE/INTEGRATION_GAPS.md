# Integration Gap Register

| Priority | Enforcement point | Required work | Acceptance evidence |
|---|---|---|---|
| Critical | Boot image/handoff | Invoke A verification in actual loader/handoff | Positive/negative boot tests and platform evidence |
| Critical | Sensitive kernel operations | Bind B/F5 decisions before side effects | Call-site inventory and denial-path tests |
| Critical | Memory/page tables | Enforce W^X and mapping policy in real mapper | Mapping tests plus runtime/QEMU evidence |
| Critical | Device/DMA | Gate driver lifecycle and DMA/IOMMU setup | Device tests and platform evidence |
| Critical | Scheduler/loader | Bind D identity/capabilities to execution | Cross-process runtime tests |
| Critical | IPC transport | Mediate endpoint/message operations | Real transport denial and malformed-message tests |
| Critical | Network stack | Route ingress/egress through E policy | Live stack/NIC integration tests |
| High | Control plane | Authenticate and authorize F commands | Replay, authorization and audit tests |
| High | Recovery | Define bounded rollback/recovery | Fault-injection and recovery tests |

A row closes only with code review and reproducible evidence, not documentation edits.
