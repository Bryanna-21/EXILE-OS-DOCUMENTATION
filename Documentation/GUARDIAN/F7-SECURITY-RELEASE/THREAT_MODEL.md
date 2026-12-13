# GUARDIAN Threat Model

## Assets
Boot integrity state, policy configuration, kernel memory/device state, process identities, capabilities, IPC endpoints, network flows, threat events, administrative authority and recovery state.

## Adversaries
Unprivileged local processes; compromised services; hostile network peers; malicious or faulty drivers; unauthorized policy administrators; and accidental operator error.

## Objectives
Kernel-resource integrity; least privilege; trustworthy boot-state reporting; bounded parsing/resource use; principal isolation; controlled administrative actions; and recoverable response.

## Assumptions
The configured compiler/toolchain and build inputs are trusted for the tested build. Host tests do not attest firmware. Caller context is trusted only where the relevant production integration validates it. Privileged kernel code remains in the trusted computing base.

## Out of scope for current evidence
Physical attacks, firmware compromise, hardware key custody, complete side-channel resistance, DMA/IOMMU enforcement, live-network deployment and complete production-call-site coverage.

Every threat must map to a mitigation, verified enforcement point and evidence. Otherwise record a residual risk.
