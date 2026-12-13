# EUK Phase 1 — VM Runtime Integration Boundary

**Source repository:** `Bryanna-21/EXILE-OS`  
**Source branch:** `delivery/euk-phase1-vm-activation-2026-12-13`  
**Roadmap phase:** Phase 1 — Complete virtual-memory activation  
**Status:** Initial integration layer implemented; hardware activation and end-to-end process lifecycle remain incomplete.

## Purpose

This change introduces a narrow composition layer over the existing H1/H2/E3/E4 implementations. It does not replace the physical allocator, page-table implementation, address-space policy, or TLB machinery.

The intended ownership path remains:

`H1 frame allocator → H2 ownership → E3 PageTableVm → E4 AddressSpace`

The new code is under `ExileKernel/src/runtime/` and is compiled only with the explicit `--vm-runtime` option. That option requires `--high-half`. The normal build and boot path do not construct or activate a process address space.

## Module map

| File | Responsibility |
|---|---|
| `runtime/mod.rs` | Opt-in runtime module exports |
| `runtime/frame_ownership.rs` | Process-labelled `FrameSource` adapter delegating to the existing H2-backed E3 source |
| `runtime/vm_runtime.rs` | Factory composing H2 ownership with the existing E4 address-space constructor |
| `runtime/address_space_activation.rs` | Single-CPU guard around E4's existing activation manager |

## Ownership behavior

`ProcessFrameSource` wraps `e3::vm::h2_frame_source::H2FrameSource` and labels all frames allocated through that source with `FrameOwner::Process(process_id)`.

It does not call H1 directly. It delegates allocation, validation, and release to the H2-backed source. Its audit method verifies the requested process identity and invokes the H2 manager's audit.

At this stage, the source labels all frames in one process address space with the process owner, including page-table frames. A distinct per-frame-role ownership policy has not been introduced. That policy must be reviewed before a more granular ownership scheme is added.

## Address-space construction

`create_process_address_space` accepts the existing E4 dependencies:

- an exclusive mutable borrow of `H2Memory`;
- a validated `PageTableMemory` backend;
- a `TlbInvalidator`;
- a frame scrubber;
- E3 VM configuration and E4 region policy/quota;
- the process identity and address-space handle.

It creates a process-labelled H2 frame source and passes it to `e4::AddressSpace::create`. The factory does not create a second allocator or page-table implementation.

The result is constructed but inactive. The caller must retain the H2 manager borrow for the source lifetime and must not activate the root until the backend is proven to map the currently executing kernel code, stack, and required kernel services.

## Activation boundary

E4's existing `ActivationManager` owns one `RootLoader` while tracking multiple CPU slots. A single loader cannot safely represent multiple CPUs. The new `SingleCpuActivation` wrapper therefore binds the manager to one configured local CPU and rejects activation/deactivation requests naming another CPU.

Construction validates the fallback root and verifies that the loader currently reports that root. The wrapper delegates lifecycle and TLB-generation bookkeeping to E4. It does not implement a hardware CR3 loader and does not issue privileged instructions.

The current design is intentionally single-CPU. A per-CPU loader/manager design is required before SMP address-space activation can be supported.

## Build and validation

Compile the integration without activating it:

```sh
python3 ExileKernel/scripts/build.py --output ExileKernel/build/vm-runtime --high-half --vm-runtime --test-exit
```

The focused F4 harness includes the runtime module in host tests and in its warnings-denied `no_std` compile. The two runtime test groups cover:

- rejection of activation requests for a CPU other than the loader's CPU;
- activation/deactivation lifecycle bookkeeping;
- invalid fallback-root rejection;
- process-owner labelling and H2 audit;
- stale lease release rejection.

The static audit verifies opt-in module declaration, the high-half build prerequisite, H2 ownership delegation, the E4 constructor boundary, and the absence of a second allocator or boot-path runtime call.

CI evidence must be read from the corresponding GitHub Actions run. Host tests and compile checks do not establish hardware behavior.

## Explicitly incomplete work

This delivery is **not** completion of Phase 1. The following items remain:

1. A production `PageTableMemory` backend wired to the actual verified high-half direct-map window and the current H2-owned table frames.
2. A production frame scrubber backed by a validated writable mapping.
3. A hardware `RootLoader` with a proof that every target root maps the executing code, stack, and kernel services before CR3 is changed.
4. Integration of the U2 kernel mapping template into each process address space without exposing transitional identity mappings.
5. A per-CPU activation design and integration with SMP TLB shootdowns.
6. Migration away from the older D5 address-space allocator interface so process frames cannot bypass H2.
7. Process create/map/activate/switch/destroy/reclaim integration and failure recovery.
8. Emulator tests of actual process address-space switching, followed by separate real-hardware validation.

No CR3 activation is performed by this integration layer. No claim of ring-3 process execution, SMP-safe address-space switching, or hardware validation is made.

## Safety constraints preserved

- H1 remains the only physical frame allocator.
- H2 remains the ownership authority.
- E3 remains the page-table implementation.
- E4 remains the address-space policy/lifecycle layer.
- The default boot path remains unchanged.
- The existing `Kernel/` tree is untouched.
- No `Cargo.toml` or Serenity dependency is introduced.
