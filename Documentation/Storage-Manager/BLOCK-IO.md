# Block I/O

Device geometry is checked at registration. Each request rejects zero blocks, LBA addition overflow, capacity overrun, multiplication overflow and buffer-size mismatch. Writes reject read-only devices. Per-device mutexes serialize backend calls; active-operation references prevent deregistration during an operation.
