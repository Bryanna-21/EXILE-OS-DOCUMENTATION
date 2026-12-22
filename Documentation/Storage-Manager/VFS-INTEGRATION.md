# VFS integration

The VFS core is now merged into `EXILE-OS/main`. ESM still supplies only the abstract `VfsMountApi` contract (`mount` and `unmount`); it does not yet provide a concrete adapter to `exile::vfs::Vfs`.

The current ESM `FilesystemInstance` interface exposes only a filesystem type name, while VFS requires a complete `exile::vfs::Filesystem` implementation and a registered type. Do not claim the two are integrated or bridge them with casts to unrelated objects. The next integration task must define an explicit adapter/instance contract, register real filesystem factories, and test mount/unmount end-to-end against the merged VFS implementation.
