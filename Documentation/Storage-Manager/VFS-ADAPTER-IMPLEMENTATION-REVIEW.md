# EXILE-OS Storage Manager / VFS Adapter — Implementation Review

**Review basis:** source on `delivery/storage-manager-vfs-adapter-2026-12-22`, PR #394.  
**Base:** `main` at `fe1d64940525d786d50fde1aedd74d685f8e00c4`.  
**Review type:** implementation-level source and test review; not an external human security audit.

## Scope inspected

- ESM `DeviceRegistry`, `FilesystemInstance`, `FilesystemDriver`, `FilesystemRegistry`, `StorageManager`, and `VfsMountApi`.
- VFS `Filesystem`, type registration, explicit-instance `mount`, `mount_new`, and `unmount`.
- Adapter ownership, error mapping, mount/unmount locking, and device pin release.
- New adapter tests, existing ESM tests, existing VFS tests, CMake wiring, and host CI workflow.

## Review findings

### Accepted implementation properties

1. **No fake filesystem implementation:** the adapter requires an ESM instance that implements `VfsFilesystemInstance` and exposes a real `shared_ptr<exile::vfs::Filesystem>`. A base ESM instance or null VFS object is rejected.
2. **Type safety:** ESM and VFS filesystem type names must match before mounting. VFS also validates the type and mountpoint.
3. **Ownership:** ESM and adapter mount records retain the ESM instance; VFS retains the actual filesystem object. Ownership is released only after VFS confirms unmount.
4. **Transactional mount:** ESM allocates its ownership records before calling the VFS adapter. The adapter likewise records ownership before VFS mount. Failed mount removes provisional records and releases the device pin.
5. **Busy unmount safety:** if VFS reports busy or another error, both ESM and adapter retain their records and the device pin.
6. **Device removal:** registry-level mount pins prevent direct `DeviceRegistry::unregister_device()` from bypassing the manager's mounted-volume check.
7. **Concurrency:** the Storage Manager operation mutex serializes manager lifecycle transitions; manager and adapter state maps are protected by their own mutexes.
8. **Read-only propagation:** explicit, device, and partition read-only state are combined and passed to VFS mount options.
9. **Error propagation:** VFS errors are mapped to the closest existing ESM error; unsupported permission/space distinctions are not silently converted to success.
10. **Privilege boundary:** adapter construction requires explicit VFS credentials; it does not silently create a privileged mount context.

### Known architectural limitations

1. **No production disk filesystem driver:** the repository does not yet contain a disk-backed filesystem driver implementing `VfsFilesystemInstance`. The adapter integration is exercised with the actual VFS `MemoryFilesystem` implementation, which is a real VFS implementation but not persistent disk storage. This PR does not make arbitrary disks mountable.
2. **VFS registration contract:** the current VFS registration API requires a factory even when ESM supplies a volume-specific instance. The adapter registers a sentinel factory that returns null; explicit `Vfs::mount` works, while `mount_new` for that type reports `io`. A future VFS API could represent externally instantiated types explicitly, but this PR avoids broad VFS header/core changes.
3. **Lifecycle ownership invariant:** production callers must route mount/unmount/device removal through `StorageManager`. Direct external calls to `Vfs::unmount` or `VfsMountAdapter::unmount` can bypass ESM's corresponding ownership records because the existing public VFS API has no callback into Storage Manager. This is an integration usage constraint, not a new kernel/service ABI.
4. **Hardware evidence:** host validation does not establish no_std, kernel target, QEMU, or physical hardware readiness.

## Test evidence

The new host workflow builds and runs:
- Existing ESM regression tests.
- Existing VFS regression tests against the merged VFS source.
- New ESM/VFS adapter integration tests.

The workflow separately runs Debug, Release, ASan/UBSan, and GCC `-fanalyzer -Werror` on the production Storage Manager/VFS library targets. It uploads the combined command output as `storage-manager-vfs-validation-logs`.

The local runner also executed the three host test executables in Debug, Release, and ASan/UBSan configurations and ran GCC analyzer on the relevant library translation units. Those local runs used reconstructed source archives; the GitHub Actions run is authoritative for the exact branch checkout.

## Review verdict

**Conditionally acceptable for merge as an integration adapter**, provided the latest PR #394 quality and host-validation workflows are green. It is not production storage acceptance and must not be described as FAT32, persistent disk support, hardware readiness, or complete filesystem-driver integration.

The next milestone remains the FAT32 read-only driver, which must implement `VfsFilesystemInstance` using a real VFS filesystem object and exercise actual disk-image reads and corruption cases.
