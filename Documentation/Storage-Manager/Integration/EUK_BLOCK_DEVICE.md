# EUK block-device contract mapping

EUK `Nebula-Kernel/Source/EUK/src/block.rs` defines `BlockRequest { lba, blocks }`, `BlockError`, and a mutable `BlockDevice` trait with block size/count and read/write methods. ESM mirrors validated request semantics in its portable C++ `BlockDevice` abstraction but does not bind across Rust/C++ ABI or call privileged kernel code.

A future platform adapter must be implemented at a reviewed service boundary. Do not expose Rust trait layout, invent syscall numbers, or treat a host memory device as hardware.
