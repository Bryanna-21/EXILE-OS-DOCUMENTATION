#!/usr/bin/env python3
"""Validate the EUK architecture contract bundle using only the Python standard library."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "Documentation" / "Architecture" / "EUK"
MATRIX = DOCS / "EUK_CONTRACT_MATRIX.json"
REQUIRED = (
    "README.md",
    "EUK_SERVICE_SUPERVISION.md",
    "EUK_SERVICE_PROTOCOL.md",
    "EUK_DRIVER_SERVICE_CONTRACT.md",
    "EUK_EXECUTION_CONTRACT.md",
    "EUK_BOOT_TRUST_CHAIN.md",
    "EUK_VALIDATION_MATRIX.md",
    "EUK_CONTRACT_MATRIX.json",
)
errors: list[str] = []


def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def main() -> int:
    for relative in REQUIRED:
        require((DOCS / relative).is_file(), f"missing required contract file: {relative}")

    if errors:
        return report()

    try:
        matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"contract matrix is not valid JSON: {exc}")
        return report()

    require(matrix.get("schema_version") == 1, "unsupported schema_version")
    require(
        matrix.get("status") == "architecture_contract_not_runtime_evidence",
        "matrix status must preserve the architecture-only evidence boundary",
    )
    require(matrix.get("release_policy", {}).get("release_authorized") is False,
            "release_authorized must remain false")
    contracts = matrix.get("contracts")
    require(isinstance(contracts, list) and len(contracts) >= 5,
            "matrix must contain at least five contract records")

    seen_ids: set[str] = set()
    for item in contracts if isinstance(contracts, list) else []:
        require(isinstance(item, dict), "each contract entry must be an object")
        if not isinstance(item, dict):
            continue
        contract_id = item.get("id")
        require(isinstance(contract_id, str) and contract_id not in seen_ids,
                f"missing or duplicate contract id: {contract_id!r}")
        if isinstance(contract_id, str):
            seen_ids.add(contract_id)
        document = item.get("document")
        require(isinstance(document, str), f"{contract_id}: document must be a string")
        if isinstance(document, str):
            require((DOCS / document).is_file(), f"{contract_id}: missing document {document}")
        require(bool(item.get("owner")), f"{contract_id}: owner is required")
        require(bool(item.get("depends_on")), f"{contract_id}: dependencies are required")
        require(bool(item.get("acceptance")), f"{contract_id}: acceptance criteria are required")

    # Validate relative Markdown links in this contract bundle. External URLs and
    # mailto links are intentionally outside this local repository check.
    link_pattern = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
    for source in sorted(DOCS.glob("*.md")):
        content = source.read_text(encoding="utf-8")
        require("Status:" in content, f"{source.name}: explicit status declaration missing")
        for target in link_pattern.findall(content):
            target = target.strip()
            parsed = urlsplit(target)
            if parsed.scheme or target.startswith("//"):
                continue
            path = unquote(parsed.path)
            if not path:
                continue
            resolved = (source.parent / path).resolve()
            require(resolved.is_file(), f"{source.name}: broken local link {target}")

    return report()


def report() -> int:
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"EUK architecture validation: FAILED ({len(errors)} error(s))")
        return 1
    print(f"EUK architecture validation: PASS ({len(REQUIRED)} required files; JSON, evidence policy, and local links checked)")
    print("Scope: documentation consistency only; no kernel build or runtime claim.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
