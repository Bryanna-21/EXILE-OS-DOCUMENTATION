# EXILE-OS Storage Manager

Native portable storage-coordination core. Start with `ARCHITECTURE.md`, then `DEVICE-REGISTRY.md`, `BLOCK-IO.md`, `PARTITION-MANAGER.md`, `FILESYSTEM-COORDINATION.md`, and `VFS-INTEGRATION.md`.

The source is a C++17 host-tested library. The VFS core is now present on `main`, but a concrete ESM-to-VFS adapter, physical block backend, on-disk filesystem driver, and process-facing service ABI remain unfinished. Host validation is not kernel, QEMU, or hardware validation.
