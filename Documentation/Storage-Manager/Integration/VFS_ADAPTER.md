# VFS adapter boundary

`VfsMountApi` is an intentionally narrow host-testable boundary: `mount(target, instance, read_only)` and `unmount(target)`. The adapter must return success only after the VFS namespace transaction commits. ESM records a mounted volume only after that success. A failed VFS mount leaves no ESM mount record.

The VFS core is now merged into `EXILE-OS/main`. ESM still has no concrete adapter. The ESM filesystem instance contract and VFS filesystem interface are not interchangeable; integration must use a reviewed, explicit bridge.
