# File destination manifest

| Package path | Eventual destination | Purpose |
|---|---|---|
| `VFS-SOURCE/EXILE-OS/Userland/VFS/**` | `Bryanna-21/EXILE-OS/Userland/VFS/**` | VFS core header, implementation, and standalone library CMake build |
| `VFS-TESTS/EXILE-OS/Userland/VFS/tests/**` | `Bryanna-21/EXILE-OS/Userland/VFS/tests/**` | Automated host tests |
| `VFS-SOURCE/EXILE-OS/Userland/VFS/tests/CMakeLists.txt` | `Bryanna-21/EXILE-OS/Userland/VFS/tests/CMakeLists.txt` | Repository-local host test target |
| `VFS-TESTS/CMakeLists.txt` | ZIP review artifact only | Standalone package test build glue |
| `VFS-DOCUMENTATION/EXILE-OS-DOCUMENTATION/Documentation/VFS/**` | `Bryanna-21/EXILE-OS-DOCUMENTATION/Documentation/VFS/**` | Architecture, reconnaissance, driver interface, security, operations, tests, limitations |
| `INTEGRATION/*.md` | `Bryanna-21/EXILE-OS-DOCUMENTATION/Documentation/VFS/Integration/**` | ESS, process, IPC, Storage Manager handoff and file mapping |
| `README.md`, `IMPLEMENTATION-STATUS.md`, `BUILD-LOGS/**`, `SHA256SUMS` | ZIP review artifact only; optionally copy status/build evidence to docs repo | Delivery summary and reproducible evidence |

No files in either GitHub repository were changed. `Kernel/` and the default boot path were not touched.
