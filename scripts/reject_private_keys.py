from __future__ import annotations

import sys
from pathlib import Path

MARKER = "-----BEGIN " + "PRIVATE KEY-----"
SKIP = {".git", ".venv", "__pycache__", "node_modules"}


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    hits = []
    for path in root.rglob("*"):
        if any(part in SKIP for part in path.parts) or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if MARKER in text and path.name != "reject_private_keys.py":
            hits.append(str(path.relative_to(root)))
    print("private key blocks" if hits else "no private key blocks")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
