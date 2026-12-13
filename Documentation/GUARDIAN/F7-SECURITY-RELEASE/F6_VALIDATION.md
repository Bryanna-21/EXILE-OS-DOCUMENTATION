# F6 — Validation Gate

F6 adds a fail-closed validation orchestrator and static scope audit for the A1–F5 regression set. Existing phase runners remain responsible for their own no_std compilation and host tests. F6 also checks Python syntax, source boundaries, required files and whitespace.

## Recorded merge evidence
- PR: #147
- Merged commit: `4e72580da0c1162aa84d2254393c0fe7f7837cc7`
- Checked head: `5fe75caac8841a6f68739a4219b3bac34d465c12`
- Check runs on that head: 29 successful, 0 failed, 0 pending.

This is CI evidence for that revision, not QEMU execution, physical hardware, DMA/IOMMU enforcement, live network integration or complete production-call-site mediation.
