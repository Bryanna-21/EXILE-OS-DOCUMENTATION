# EXILE-OS independence programme — Phase 0 CI baseline

**Snapshot date:** 2026-12-22  
**Code repository:** `Bryanna-21/EXILE-OS`  
**Documentation repository:** `Bryanna-21/EXILE-OS-DOCUMENTATION`  
**Code baseline:** `af90c6b41e7cde0d7569dfcf29f44fd4afd6879f` (`main`)  
**Phase 0 status:** IN PROGRESS — required consolidated CI is not green.

This is a dated execution ledger, not an independence certification. It records only repository and workflow evidence inspected for this snapshot. Later results must be recorded against their exact commit SHAs.

## 1. Repository and change-control audit

| Item | Observed state |
|---|---|
| Main code repository default branch | `main` |
| Documentation repository default branch | `main` |
| Code baseline | `af90c6b41e7cde0d7569dfcf29f44fd4afd6879f` |
| Code PRs before this repair | No open PRs returned by GitHub PR search |
| Phase 0 repair | [PR #390](https://github.com/Bryanna-21/EXILE-OS/pull/390), branch `repair/phase0-euk-f3-diagnostic-2026-12-22` |
| Repair head | `5f58e9f13d4301b1c3b9ddea9ec4056a21d0ed80` |
| Documentation PRs already open | #16, #17, #18, #19 and #21; all reported mergeable at inspection |
| Protected source paths | No `Kernel/` path was changed by PR #390 |
| Default boot path | Unchanged by PR #390 |

The documentation PRs are intentionally left open. The documentation repository returned no workflow runs for the inspected PR head SHAs; this is not evidence of passing CI.

## 2. Consolidated pipeline architecture

The code repository uses `.github/workflows/pipeline.yml` and reusable composite actions. The pipeline is staged rather than a single monolithic job.

| Stage | Depends on | Produced artifact / evidence |
|---|---|---|
| Toolchain | — | `exile-toolchain-manifest` |
| Rust formatting | — | Required formatting gate |
| Quality | Toolchain + formatting | `exile-quality-evidence` |
| EUK + GUARDIAN | Toolchain + quality | `exile-euk-evidence` |
| OMNI Rust/Zig | Toolchain + quality | `exile-omni-evidence` |
| Shared core | Toolchain + quality | `exile-core-evidence` |
| Userland contract | Toolchain + quality | `exile-userland-status` |
| Canonical kernel build | EUK + OMNI + shared core | `exile-kernel-elf`, `exile-variant-builds` |
| Acceptance image | Kernel + userland | `exile-kernel-acceptance-image` |
| Runtime acceptance | Image + quality | `exile-runtime-evidence` |

The kernel-build action explicitly downloads and verifies the EUK, OMNI and shared-core evidence before producing the canonical kernel artifacts. The image stage consumes the kernel ELF and userland status artifacts. The runtime stage consumes the exact image artifact, quality evidence and variant-build manifest.

Required downstream stages are dependency-gated. A failed prerequisite causes dependent jobs to be skipped; such skips must not be represented as successful runtime validation.

## 3. Mainline CI baseline result

Workflow: [EXILE OS CI Pipeline, run 51098387419](https://github.com/Bryanna-21/EXILE-OS/actions/runs/51098387419)  
Commit: `af90c6b41e7cde0d7569dfcf29f44fd4afd6879f`

| Job | Result |
|---|---|
| Rust formatting gate | PASS |
| Toolchain artifact | PASS |
| Quality evidence artifact | PASS |
| OMNI Rust/Zig regression | PASS |
| Shared scheduler/memory/interrupt/platform | PASS |
| Userland integration status | PASS |
| EUK and GUARDIAN regression | FAIL |
| Kernel ELF artifact | SKIPPED (failed dependency) |
| Kernel acceptance ISO | SKIPPED (failed dependency) |
| Boot and runtime evidence | SKIPPED (failed dependency) |

The EUK validation action reported 2,100 tests passed before `scripts/test_f3_config.py` failed. The failing assertion expected the high-half build guard to identify VM self-test fault injection, while the diagnostic named only generic fault injection. The failure was in the diagnostic contract; the incompatible build profile was already rejected. The underlying build restriction was not relaxed.

## 4. Phase 0 repair candidate

[PR #390](https://github.com/Bryanna-21/EXILE-OS/pull/390) changes one diagnostic string in `Nebula-Kernel/Source/EUK/scripts/build.py` to explicitly name VM self-test fault injection.

The change preserves the rejection behavior and does not modify the default boot path, `Kernel/`, security gates, or acceptance criteria.

At the time of this snapshot:
- Exact-head formatting gate: PASS.
- Toolchain artifact job: PASS.
- Quality evidence job: IN PROGRESS.
- Remaining downstream exact-head jobs: not yet reported as complete.

PR #390 is therefore **NOT ACCEPTED** at this snapshot. It must pass the complete required pipeline on exact head. The repository owner retains merge control; this programme does not merge PRs.

## 5. Evidence and status rules

- Host tests, `no_std` builds, native kernel builds, QEMU boot, QEMU runtime and physical hardware are separate evidence classes.
- A workflow definition, queued run, partial run or skipped dependent job is not a pass.
- Evidence is reusable only when its exact tested tree and commit are identified.
- No milestone is accepted solely because code exists or a workflow is green.
- QEMU results do not establish physical-hardware support.
- K5 release authorization remains false until real production cryptography, trusted-root provisioning, authenticated boot integration, durable anti-rollback and recovery backends, and all required security/runtime reviews are demonstrated.

## 6. Phase 0 exit criteria

- [ ] PR #390 complete required CI passes on its exact head.
- [ ] Mainline required pipeline is green after the repair is merged by the repository owner.
- [ ] All required pipeline stages execute or have explicitly documented, justified exclusions.
- [ ] Artifact hand-offs are verified by consuming stages.
- [ ] Failure diagnostics identify the actual failing command/test.
- [ ] No required security or runtime gate is weakened.
- [ ] A new baseline SHA and full workflow run are recorded.

**Current disposition:** Phase 0 remains IN PROGRESS. The baseline is known, one concrete EUK regression has a narrowly scoped repair candidate, and full-pipeline acceptance is pending.

## 7. Repository protection visibility limitation

The repository rulesets endpoints returned empty lists for both repositories. The branch-protection endpoints for `main` returned HTTP 403 (resource not accessible by the GitHub integration), so classic branch-protection settings and required-check configuration could not be independently inspected. No protection settings were changed. This remains an audit limitation; repository-owner confirmation or an authorized read is required before claiming branch-protection policy was verified.

## 8. Workflow inventory and duplication review

The code repository's current `.github/workflows/` tree contains exactly three workflow files:

| Workflow | Trigger | Role |
|---|---|---|
| `pipeline.yml` | Pull requests, pushes to `main` for tracked source/workflow paths, manual dispatch | Consolidated required build, quality, subsystem, artifact and runtime pipeline |
| `toolchain.yml` | Manual dispatch and pushes to `main` touching `Toolchain/**` or the OMNI toolchain pin | Standalone toolchain build using the same composite toolchain action |
| `release.yml` | Version tags matching `v*` | Separate tagged-release pipeline with a fail-closed K5/K7, installable-image and root-filesystem gate |

**Potential duplicate:** a qualifying push to `main` that changes `Toolchain/**` starts both `pipeline.yml` and `toolchain.yml`. The consolidated pipeline already runs the same toolchain composite action and produces the artifact consumed by downstream stages. The standalone workflow remains useful for manual toolchain-only diagnosis, but its automatic push trigger duplicates work. No trigger was changed during this audit; any removal should be made as a separate CI change after confirming no external required-check consumer depends on the standalone workflow.

The tagged release workflow is not a duplicate of the pull-request pipeline: it re-runs the stages on a release tag and publishes only when K5/K7 evidence, installable media and a produced userland root filesystem are all positively demonstrated. Its current gate deliberately blocks release when those requirements are absent.

## 9. Follow-on exact-head CI finding — U4 audit scope

The first PR #390 run (run 51099610281, exact head `5f58e9f13d4301b1c3b9ddea9ec4056a21d0ed80`) advanced past the F3 host-validation failure. Host validation passed with 2,100 tests and the selected host scope passed. Formatting, quality, OMNI, shared core and userland also passed.

The EUK ownership audit then failed in `scripts/audit_u4.py`. Its historical U4 baseline check compared the entire current fork against a fixed upstream snapshot, so unrelated inherited differences in `Kernel/`, H1 and H2 failed a PR that changed only the build diagnostic. Its Cargo-manifest check also searched the full repository diff, even though the no-Cargo constraint applies specifically to EUK and the repository intentionally has other Rust workspaces.

The repair in PR #390 now:
- checks protected `Kernel/`, H1 and H2 paths against the actual PR diff from the `origin/main` merge base;
- retains those checks for every PR, so touching protected paths still fails;
- scopes the no-Cargo-manifest invariant to `Nebula-Kernel/Source/EUK`;
- preserves the historical U4 delivery-baseline checks when a PR actually changes U4 deliverables.

The updated PR head is `e73d2294435b66b6267dde7e9efd89f610efea72`. Consolidated CI run [51100976489](https://github.com/Bryanna-21/EXILE-OS/actions/runs/51100976489) has started; its exact-head result is pending. Phase 0 remains IN PROGRESS.

### Exact-head rerun

A final docstring correction in `audit_u4.py` updated the PR head to `b3089fa4fef74a14726e5397337a25f305740903`. The prior run 51100976489 was cancelled when PR #390 was closed/reopened to generate a new pull-request event, because the GitHub integration's branch update did not itself enqueue a new run. Run [51101166755](https://github.com/Bryanna-21/EXILE-OS/actions/runs/51101166755) is the exact-head run for `b3089fa4fef74a14726e5397337a25f305740903`; formatting and toolchain have passed, quality is running, and all later stages remain pending. The PR is open and unmerged.

The first reopen-triggered run 51101166755 was cancelled by the subsequent pull-request event. The active exact-head attempt is now [run 51101302587](https://github.com/Bryanna-21/EXILE-OS/actions/runs/51101302587), run number 124, on the same latest head `b3089fa4fef74a14726e5397337a25f305740903`. Formatting and toolchain jobs are currently running; no result is inferred yet.
