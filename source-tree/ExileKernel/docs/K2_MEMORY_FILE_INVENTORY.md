# K2-MEM file inventory

This integration slice intentionally reuses existing production mechanisms rather than cloning
them. Seven new files are limited to acceptance documentation, a source-contract audit, a QEMU
execution harness, a manifest, and an isolated GitHub Actions workflow.

Existing implementation under test:
- `src/frame_alloc.rs`: sole H1 physical allocator.
- `src/h2/`: H2 frame identity, leases, ownership, pinning and release.
- `src/h3/`: H3 eligibility, planning, recovery and reclamation coordination.
- `src/u2/`: real page-table construction, transactions, W^X and guard verification.
- `src/u3/`: live guarded stack mapping, unmapping, TLB invalidation and backing release.

K2-MEM extends the existing E3 VM owner, its audit, the H2-backed U2 adapter and the opt-in
self-test path. It does not add a second allocator, page-table writer, TLB implementation or
process manager. The active-root probe is compiled only for the explicit high-half self-test
image; the default boot entry and protected Kernel/ content remain unchanged.


## Active-root integration files

- `src/e3/vm/space.rs`: validated borrowed U2 root-template import, loaded-root teardown guard and H2-handoff rejection.
- `src/e3/vm/audit.rs`: verifies shared root entries without counting their page tables as E3-owned.
- `src/e3/vm/map.rs` and `src/e3/vm/huge_page.rs`: reserve the shared identity PML4 slot from user mappings.
- `src/u2/boot_adapter.rs`: scoped H2 owner borrow for the E3 H2FrameSource.
- `src/vm_selftest.rs` and `src/kernel.rs`: BSP-only CR3 load/access/unmap/restore probe after U2 activation.
- `scripts/test_k2_memory_qemu.py`: active-root QEMU matrix for pc and q35.

The probe returns to U2 before releasing E3-owned tables. The U2 shared tables remain owned by the
active kernel root throughout.
