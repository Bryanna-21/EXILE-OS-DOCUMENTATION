# Known limitations

No physical block backend; no on-disk filesystem driver; no GPT backup-header recovery or mirrored metadata validation; no ESS/service ABI; no concrete VFS adapter; no process-facing API; no kernel/QEMU/physical tests. Device IDs use monotonically allocated slots in this instance and do not persist across manager restart. Probe callbacks run under the filesystem registry lock and must remain bounded/non-reentrant. The VFS mount API is currently an abstract contract only.
