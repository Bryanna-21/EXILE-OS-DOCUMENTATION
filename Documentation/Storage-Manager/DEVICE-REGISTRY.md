# Device registry

Registration requires a non-null backend, unique name, power-of-two logical block size in the supported range, nonzero capacity and representable byte capacity. IDs are slot/generation pairs. Active operations pin the record; removal returns busy while operations remain active. Mounted devices are protected by StorageManager until VFS confirms unmount.
