# Evidence Ledger

| Evidence class | Can establish | Cannot establish alone |
|---|---|---|
| Static source audit | Checked source paths/patterns | Runtime correctness or complete mediation |
| no_std compile | Targeted source compiles under configured constraints | Runtime behaviour |
| Host unit tests | Tested logic in host environment | Hardware, timing, interrupt or device behaviour |
| QEMU tests | Behaviour in a specific emulated configuration | Physical hardware and firmware trust |
| Hardware tests | Behaviour on tested hardware/configuration | Universal platform correctness |
| Integration tests | Tested call sites use the security gate | Untested call sites or bypasses |

F6 head had 29/29 successful check runs. Merge commit: `4e72580da0c1162aa84d2254393c0fe7f7837cc7`. Preserve workflow URLs/logs with formal audit packages; do not generalize beyond that commit.
