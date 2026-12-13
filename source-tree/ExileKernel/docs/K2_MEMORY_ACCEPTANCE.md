# K2-MEM acceptance and evidence

The K2-MEM workflow keeps source audits, host tests, and QEMU execution as separate evidence.

| Requirement | Evidence |
| --- | --- |
| H1 is the only physical frame allocator | `audit_k2_memory.py` checks the H2/H1 ownership boundary |
| H2 owns frame leases and page-table/stack backing | H2 source contract plus H2 host tests |
| Transactional page-table writes and rollback | U2 transaction tests included in the combined U2/U3 host suite |
| W^X and supervisor-only mappings | U2 real-table verifier and QEMU protection probes |
| Actually unmapped guard pages | U2 page-table walk, U3 stack model, QEMU guard probes |
| Live stack map/unmap/reclaim | combined U2/U3 host tests and high-half QEMU boot |
| Exhaustion, stale/double release, rollback and leak accounting | H2/U2/U3 host regression suites |
| Default boot remains unchanged | Default-image QEMU BOOT_OK case |
| No_std production path | U3 warnings-denied no_std compilation and pinned kernel builds |

## QEMU matrix

The dedicated runner builds each image from repository source and requires the kernel's own serial
diagnostic plus the expected `isa-debug-exit` status:

- default Multiboot: exit 33 and `EUK BOOT_OK`;
- high-half plus U3: exit 33 and `EUK: U3 selftest ok`;
- high-half plus E3 self-test: on both `pc` and `q35`, exit 33 after E3 inherits the verified U2 identity/kernel root entries, loads its own root into CR3, accesses a user mapping and its identity alias, unmaps with local INVLPG, restores U2 CR3, clears the loaded-root state and tears down; serial marker `EUK VM: active E3 CR3 map/unmap OK`;
- high-half text write, rodata write, and data execution: expected fault exit 35;
- U2 stack guard and U3 stack-overflow guard: expected fault exit 35.

QEMU/TCG is emulator evidence only. It is not real-hardware evidence. A build or host test alone is
not counted as a boot or protection-fault result. The no_std host compile is a separate gate from
QEMU boot evidence and must pass before the emulator matrix runs.

## Out of scope

General-purpose process-owned address spaces, ring-3 execution, remote TLB shootdown, SMP, UEFI
high-half activation, and AArch64 remain outside K2-MEM. The active E3 probe is BSP-only QEMU
evidence; it does not establish physical-hardware or multicore safety.
