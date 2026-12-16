# EUK boot trust and update chain

**Status:** Target security architecture. Existing boot-integrity and package-trust mechanisms must be audited independently; this document does not claim an end-to-end verified chain.

## 1. Security objective

Only an authorized kernel image, selected under explicit version and recovery policy, may be launched by a trusted boot stage. Updates must not silently downgrade the platform or leave it unbootable after power loss.

The chain begins at a platform trust anchor. A signature check performed by an unauthenticated loader does not establish a trusted boot chain.

## 2. Trust chain

    Platform trust anchor (for example authenticated UEFI Secure Boot)
      -> authenticated first-stage loader
      -> signed boot manifest
      -> kernel image digest, size, target, and version
      -> policy validation (key, version, hardware/ABI constraints)
      -> kernel handoff with verified measurement
      -> kernel treats trust state as input, not self-attested fact

Each link authenticates the next link and binds exact bytes, version, target architecture, and relevant policy metadata. The verifier rejects unknown algorithms, malformed encodings, duplicate fields, ambiguous key identifiers, unsupported versions, and signature mismatch.

## 3. Key policy

Production signing keys remain offline and outside the source tree. Test keys are generated per test run and cannot be promoted to production trust anchors. Key material is never logged.

Policy defines accepted algorithms and parameters, trusted keys and identifiers, revocation and rotation, authorization scope per key, manifest schema, signature domain separation, and failure behavior. A key authorized for development images must not implicitly authorize release images.

## 4. Anti-rollback

A signed version number alone does not prevent rollback: the verifier needs trusted monotonic state. The source may be a TPM NV counter, secure element, or another platform-backed mechanism with explicit threat assumptions.

Policy defines an epoch and minimum accepted security version. Update commit advances monotonic state only after the new image is durably staged and verified. If no trustworthy monotonic primitive exists, anti-rollback is reported unsupported; a file beside the image is not equivalent.

## 5. Power-loss-safe update transaction

Use two independently verifiable boot slots or an equivalent recoverable staging design:

1. verify signature, target, version, and compatibility;
2. write the inactive slot without modifying the known-good slot;
3. flush and verify exact written bytes;
4. persist a pending-boot record with bounded attempt count;
5. boot the candidate while retaining the known-good slot;
6. require authenticated success confirmation from the expected kernel;
7. commit the version floor and mark the slot active;
8. otherwise decrement attempts and return to the known-good image.

Every transition must be crash-consistent. Define storage atomicity, flush semantics, torn-write detection, and corrupt-metadata recovery. The monotonic version floor must not advance before a recoverable candidate exists.

## 6. Recovery

Recovery images have an explicit trust policy and narrower authority than normal boot. Recovery must not disable signature checks, lower the rollback floor, or accept unsigned images for convenience. If no trusted image is available, fail closed and report a diagnosable state.

Changing keys or version policy requires authenticated operator action and an auditable record.

## 7. Required validation

- Accept known-good signatures and reject modified images.
- Reject wrong keys, revoked keys, wrong targets, malformed manifests, and algorithm confusion.
- Test key rotation and revocation.
- Test rollback using the actual monotonic primitive.
- Inject power loss at every update transaction boundary.
- Recover from corrupt/torn metadata.
- Test candidate boot failure and automatic fallback.
- Verify reproducible artifacts and signatures independently.
- Validate the Secure Boot chain on supported hardware.

## 8. Current evidence boundary

See [BootIntegrity.md](../../BootIntegrity.md), K5 release-readiness documentation, and the K5 manifest for actual status. Package signing, signed manifests, or a successful boot test must not be represented as proof of a fully authenticated kernel boot chain. Release authorization remains blocked until the trust anchor, anti-rollback primitive, update recovery, reproducibility, security review, and hardware evidence are accepted.

## 9. K5 signed-statement and cleanup contract (2026-12-17)

The K5 authentication boundary now defines one canonical, allocation-free signed statement. A reviewed streaming SHA-256 provider must process these byte parts in this exact order:

1. Domain tag: `EXILE-EUK-K5-IMAGE-V1\0`.
2. Image security version as an unsigned 64-bit little-endian value.
3. Exact image length as an unsigned 64-bit little-endian value.
4. The 16-byte signing-key identifier.
5. The exact image bytes.

This binds version and key identity to the signature, preventing a valid signature over unchanged image bytes from being replayed with substituted version/key metadata. Update-slot verification must recompute this complete statement from the receipt; comparing image bytes alone is insufficient.

The update transaction also distinguishes a failed cleanup from a completed abort. If staging or verification fails and the inactive slot cannot be discarded, state becomes `CleanupRequired`; the operation returns `RollbackFailed`, and cleanup must be retried before the transaction can be considered aborted. A failed discard is never silently converted into `Aborted`.

**Important limit:** these are authentication and transaction contracts plus regression tests. The K5 repository still has no reviewed production signature-verification provider, no provisioned production trust root, and no durable TPM/UEFI anti-rollback or update backend. The test hash/signature doubles are not production cryptography. K5 release authorization remains false.
