# GUARDIAN F7 — Security Release Gate

## Purpose

F7 is the final software release-readiness gate for the current GUARDIAN implementation set. It does not introduce a production security engine. It verifies that the phase runners, source boundaries, and CI acceptance sequence are present and fail closed.

## Included acceptance stages

- Static release-scope and source-boundary audit.
- F6 regression audit.
- Complete phase regression sequence: A1, A2, A3, A4, A5, B, C, D, E, F, and F5.
- Pinned Rust toolchain, Python syntax validation, and patch-integrity checks.
- Read-only GitHub Actions permissions; failed stages are not masked.

## Evidence boundaries

F7 consolidates existing static, no_std compilation, and host-test evidence. It does not create QEMU, firmware Secure Boot, TPM, physical-hardware, DMA/IOMMU, live-network, or complete production-call-site mediation evidence.

GUARDIAN A5 remains dormant. The default boot path is unchanged. No claim of hardware enforcement or complete mediation follows from a green release workflow.

## Repository separation

Implementation, test runners, audit scripts, and CI live in the EXILE-OS code repository. This document belongs in EXILE-OS-DOCUMENTATION.
