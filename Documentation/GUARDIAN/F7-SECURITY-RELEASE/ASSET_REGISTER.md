# Asset Register

| Asset | Security property | Phase | Evidence boundary |
|---|---|---|---|
| Boot image/handoff | Authenticity/integrity | A | Software interfaces/tests; not platform attestation |
| Policy rules/decisions | Integrity/authorization | B | Policy-engine compile and host tests |
| Kernel memory/devices | Isolation/authorization | C | Guard contracts; not live page-table/DMA enforcement |
| Process identity/capabilities | Isolation/least privilege | D | Identity and capability contracts |
| IPC messages/endpoints | Integrity/authorization | D | Host contract tests; not complete transport mediation |
| Network packets/flows | Parsing/access control | E | Host parser/firewall tests; not live NIC integration |
| Threat events/evidence | Integrity/boundedness | F | Host state-machine and bounded-evidence tests |
| Administrative control plane | Authorization/auditability | F | API/state-machine contracts; deployment integration remains |
| Mediation gateway | Consistent policy gate | F5 | Gateway tests; callers must adopt it |
| Validation evidence | Reproducibility | F6 | CI results for exact commit |
