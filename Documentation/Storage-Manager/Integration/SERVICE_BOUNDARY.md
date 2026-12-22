# Service boundary

D5 owns process lifecycle; D6 owns kernel capability/IPC/service-directory mechanisms. Existing D6 documentation describes a registry/connection broker rather than a production general service manager. No stable user-space Storage Manager syscall or IPC ABI is currently defined. ESM therefore exposes a library API only. ESS lifecycle registration, GUARDIAN authorization, process isolation, and client transport remain blocked on accepted interfaces.
