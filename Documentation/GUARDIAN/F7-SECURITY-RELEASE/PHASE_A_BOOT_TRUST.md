# Phase A — Boot Trust and Handoff

Phase A covers boot integrity declarations, image/handoff validation, trust state and early-boot security interfaces.

**Evidence boundary:** static audits, Rust compilation and host tests can validate parsing/state logic. They do not prove firmware Secure Boot, TPM measurements, signing-key custody, anti-rollback hardware or authentic execution on physical machines.

**Remaining proof:** integrate verification at the actual image-loading and handoff boundary; define key provisioning, rotation and revocation; test malformed/replayed handoffs; obtain platform-specific boot-chain evidence.

Do not describe boot as hardware-verified until that evidence exists.
