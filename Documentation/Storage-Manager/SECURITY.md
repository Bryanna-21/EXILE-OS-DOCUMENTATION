# Security

Checks include device geometry validation, overflow-safe LBA bounds, exact transfer buffer sizing, read-only enforcement, MBR/GPT bounds, GPT CRC validation, overlap rejection, partition-relative bounds, and mount state updates only after VFS success. No privileged authorization, GUARDIAN policy, namespace isolation, or hardware DMA protections are implemented here.
