#!/usr/bin/env python3
"""Validate the GUARDIAN F7 documentation bundle without external dependencies."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "Documentation" / "GUARDIAN" / "F7-SECURITY-RELEASE"
EXPECTED = {
    "README.md", "EXECUTIVE_SUMMARY.md", "SECURITY_POSTURE.md",
    "SYSTEM_BOUNDARIES.md", "THREAT_MODEL.md", "ASSET_REGISTER.md",
    "TRUST_BOUNDARIES.md", "PHASE_A_BOOT_TRUST.md", "PHASE_B_POLICY.md",
    "PHASE_C_KERNEL_DEVICE.md", "PHASE_D_PROCESS_IPC.md",
    "PHASE_E_NETWORK.md", "PHASE_F_RESPONSE.md", "F5_MEDIATION.md",
    "F6_VALIDATION.md", "EVIDENCE_LEDGER.md", "INTEGRATION_GAPS.md",
    "OPERATIONS.md", "INCIDENT_RESPONSE.md", "LOCKDOWN_RECOVERY.md",
    "RELEASE_CHECKLIST.md", "CHANGELOG.md", "MANIFEST.md",
}

def fail(message: str) -> None:
    print(f"F7 documentation validation failed: {message}", file=sys.stderr)
    raise SystemExit(1)

def main() -> None:
    if not BUNDLE.is_dir():
        fail("F7 dossier directory is missing")
    actual = {p.name for p in BUNDLE.glob("*.md") if p.is_file()}
    if actual != EXPECTED:
        fail(f"file inventory mismatch; missing={sorted(EXPECTED-actual)}, extra={sorted(actual-EXPECTED)}")

    contents = {}
    for name in sorted(EXPECTED):
        path = BUNDLE / name
        text = path.read_text(encoding="utf-8")
        if not text.strip().startswith("# "):
            fail(f"{name} must begin with a top-level Markdown heading")
        if "\r" in text:
            fail(f"{name} contains CR characters; normalize line endings")
        contents[name] = text

    readme = contents["README.md"]
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", readme)
    for target in links:
        if "://" in target or target.startswith("#"):
            continue
        if not (BUNDLE / target).is_file():
            fail(f"README link target does not exist: {target}")

    manifest = contents["MANIFEST.md"]
    if "**Total:** 23 Markdown files." not in manifest:
        fail("manifest total must match the 23-file dossier")
    for name in EXPECTED - {"MANIFEST.md"}:
        if name not in manifest:
            fail(f"manifest omits {name}")

    f6 = contents["F6_VALIDATION.md"]
    if "4e72580da0c1162aa84d2254393c0fe7f7837cc7" not in f6:
        fail("F6 merge commit reference is missing")
    if "29 successful, 0 failed, 0 pending" not in f6:
        fail("F6 check-run result is missing or inconsistent")

    for name, text in contents.items():
        if re.search(r"\bTODO\b|\bTBD\b|INSERT[_ ]HERE", text, re.IGNORECASE):
            fail(f"{name} contains an unresolved placeholder")

    print(f"GUARDIAN F7 documentation validation passed: {len(actual)} files")
    
if __name__ == "__main__":
    main()
