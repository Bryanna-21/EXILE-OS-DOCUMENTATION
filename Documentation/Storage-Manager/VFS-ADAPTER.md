# EXILE-OS Storage Manager / VFS Adapter

**Status:** integration bridge implemented on feature branches; production filesystem-driver integration remains pending.  
**Source baseline:** EXILE-OS `main` at `fe1d64940525d786d50fde1aedd74d685f8e00c4` (after merged PRs #392 and #393).  
**Code PR:** https://github.com/Bryanna-21/EXILE-OS/pull/394

## 1. Source-authoritative interface mapping

The merged ESM contract in `Userland/StorageManager/include/exile/storage/storage_manager.hpp` contains:

- `FilesystemInstance`: a polymorphic object exposing `type()`; the base ESM contract remains independent of VFS.
- `FilesystemDriver::mount(..., shared_ptr<FilesystemInstance>&)`: creates the volume-specific instance.
- `FilesystemRegistry`: registers and probes filesystem drivers.
- `VfsMountApi`: abstract `mount(target, instance, read_only)` and `unmount(target)`.
- `StorageManager`: coordinates partition validation, driver selection, VFS mount, and retained instance ownership.

The merged VFS contract in `Userland/VFS/include/exile/vfs/vfs.hpp` contains:

- `exile::vfs::Filesystem`: the actual filesystem object with type, capabilities, namespace operations, file I/O, and enumeration.
- `Vfs::register_type(type, factory)`: registers a factory for `mount_new`.
- `Vfs::mount(target, type, shared_ptr<Filesystem>, MountOptions, Credentials)`: mounts an explicitly supplied filesystem object.
- `Vfs::unmount(target, Credentials)`: refuses teardown while nested mounts, working-directory references, or open descriptors remain.

### Type mapping

| ESM | VFS | Adapter behavior |
|---|---|---|
| `FilesystemDriver::type()` | `FilesystemInstance::type()` | Must match exactly; ESM rejects a mismatched driver result. |
| `FilesystemInstance::type()` | `Filesystem::type()` | Must match exactly; the adapter rejects a mismatched VFS object. |
| `VfsFilesystemInstance::vfs_filesystem()` | `shared_ptr<Filesystem>` | Adapter-side typed extension returns the actual VFS object. Instances not implementing it are unsupported. |
| `FilesystemDriver::type()` | VFS registered type | Registered explicitly for supplied instances. |
| `FilesystemDriver::mount()` | `Vfs::mount()` | ESM creates the instance; adapter passes that same object to VFS. |
| ESM read-only flag/device/partition flags | `MountOptions::read_only` | Effective read-only is propagated to VFS. |
| ESM unmount | `Vfs::unmount()` | ESM ownership and device pin are released only after VFS confirms unmount. |

The existing VFS registration API requires a factory. The adapter registers a sentinel factory that returns a null shared pointer; this is only a type-registration marker. ESM always supplies the real volume-specific filesystem through `Vfs::mount`. The VFS `mount_new` path invokes the sentinel and returns `io` because no filesystem object is available. The adapter never calls `mount_new` for ESM-owned instances. This avoids inventing a factory that cannot construct a filesystem without a selected device and partition.

## 2. Ownership and lifetime

The driver returns a `shared_ptr<FilesystemInstance>`. A VFS-capable instance also implements the adapter-side `VfsFilesystemInstance` interface; its `vfs_filesystem()` method returns a `shared_ptr<exile::vfs::Filesystem>` owned by the same volume instance or otherwise safely shared by it. The adapter retains the ESM instance while mounted; VFS independently retains the filesystem pointer in its mount record and any open-file descriptors.

The adapter rejects a null VFS object and rejects a type mismatch. It does not create a substitute filesystem. On successful unmount, VFS first removes its mount record; only then does the adapter release its ESM instance reference. ESM then releases its own reference and the registry mount pin.

A filesystem driver must ensure that its returned VFS filesystem object remains valid for every VFS reference. The recommended implementation is for the concrete ESM instance to inherit `VfsFilesystemInstance`, own the VFS filesystem through `shared_ptr`, and return that same shared object. The base `FilesystemInstance` interface does not include VFS headers or gain a VFS dependency.

## 3. Mount/unmount state machine

```text
UNMOUNTED
  | validate target, partition and driver
  v
DEVICE_PINNED
  | create FilesystemInstance; expose actual VFS Filesystem
  v
MOUNT_PENDING
  | reserve ESM ownership records; call Vfs::mount
  +---- failure ----> erase pending records -> release device pin -> UNMOUNTED
  |
  v
MOUNTED
  | Vfs::unmount
  +---- busy/error --> remain MOUNTED (retain ESM instance and device pin)
  |
  v
UNMOUNTED (release ESM refs and registry pin)
```

The ESM operation mutex serializes manager mount, unmount, and device-removal operations. The adapter mutex independently serializes direct adapter mount/unmount calls. The manager pre-allocates both ownership records before calling VFS and hides provisional state under its mutex. Failed VFS mount rolls both records back. Failed/busy VFS unmount retains all ownership.

## 4. Device-removal protection

The original manager-level check alone did not protect callers that invoked `DeviceRegistry::unregister_device()` directly. The adapter change adds registry mount pins:

- ESM obtains a pin before driver probing/creation.
- Any failed mount path releases the pin through a scope guard.
- Successful mount retains the pin.
- Successful VFS unmount releases it.
- `unregister_device()` returns `busy` while either active I/O or mount pins exist.

The existing `StorageManager::remove_device()` mounted-volume check remains as an additional guard.

## 5. Error mapping

VFS errors are translated into the nearest existing ESM error without changing either public enum:

| VFS error | ESM error |
|---|---|
| `ok` | `ok` |
| `not_found` | `not_found` |
| `exists` | `already_mounted` |
| `read_only` | `read_only` |
| `busy`, `not_empty` | `busy` |
| `unsupported` | `unsupported` |
| `io` | `io` |
| `permission_denied`, `no_space` | `unavailable` |
| invalid path/argument, bad handle/access, loop | `invalid_argument` |

The ESM error enum has no dedicated permission-denied, no-space, path-length, or stale-handle values. Those cases are therefore intentionally collapsed to the nearest available ESM category. The original VFS error is not silently reported as success.

## 6. Read-only and VFS lifecycle behavior

The effective read-only flag is the OR of the explicit mount request, device read-only state, and partition read-only state. It is passed as `MountOptions{read_only, false, true}`. VFS enforces read-only at namespace and file-operation boundaries.

VFS requires the mount target to exist as a directory in an already mounted parent filesystem, and mount/unmount credentials must be privileged. The adapter constructor requires explicit credentials and does not default to privileged credentials. An open descriptor, nested mount, or working directory below the mount can cause VFS unmount to return `busy`; the adapter preserves its instance and ESM device pin in that case.

## 7. Tests and validation

The feature branch adds `esm_vfs_adapter_tests.cpp`, linked against the actual `exile_vfs_core` library and its real `MemoryFilesystem` implementation. The Storage Manager CMake project now builds and registers:

- Existing ESM regression tests.
- Existing VFS regression tests.
- New ESM/VFS adapter integration tests.

The integration suite covers explicit type registration, sentinel-factory behavior, rejection of an instance without the typed VFS interface, ESM/driver/VFS type mismatch, successful mount, read-only propagation, failed-mount rollback, duplicate-mount rejection, direct device-unregister protection, VFS-busy unmount retention, repeated lifecycle, concurrent lifecycle requests, shared instance lifetime, and release of device pins after unmount.

The code branch contains `Userland/StorageManager/INTEGRATION-SHA256SUMS`, a SHA-256 manifest for the changed source, test, CMake, and workflow files. The `Storage Manager VFS Integration` workflow uploads the combined Debug, Release, sanitizer, and GCC analyzer output as the `storage-manager-vfs-validation-logs` artifact (30-day retention).

### Local host validation caveat

Debug, Release, ASan/UBSan, and CTest (adapter + VFS + ESM regression executables) passed in an isolated reconstruction using the previously delivered host archives. GCC `-fanalyzer` passed for the adapter, ESM, and VFS translation units. The runner could not clone GitHub because outbound DNS/network access was unavailable, so those local runs were not built from the exact current branch checkout. GitHub Actions for PR #394 is the authoritative check of the exact committed branch source; its status must be confirmed before merge.

No kernel-target, QEMU, or physical-hardware validation is claimed.

## 8. Security and remaining limitations

- No syscall, IPC, service ABI, kernel bridge, or default boot-path change is introduced.
- No `Kernel/` files are modified.
- The adapter does not fabricate a filesystem implementation.
- The repository currently has no production disk-backed filesystem driver implementing the adapter-side `VfsFilesystemInstance` interface. The adapter is concrete, but real disk mounting remains unavailable until a driver supplies the VFS filesystem object.
- The VFS core's `MemoryFilesystem` is used only as a real VFS test implementation; it is not a disk filesystem and does not establish persistence.
- No FAT32 parser or disk format support is included.
- Host tests do not establish kernel, QEMU, or physical-hardware readiness.

## 9. Next milestone

Implement the **EXILE-OS FAT32 Read-Only Filesystem Driver** against the existing ESM block-device and VFS contracts. It must parse real FAT32 structures, provide bounded read-only operations, reject malformed/corrupt metadata safely, and use real disk-image fixtures. The driver must implement `VfsFilesystemInstance::vfs_filesystem()` by exposing its actual VFS filesystem object.
