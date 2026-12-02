#!/usr/bin/env python3
"""Copy the files in shared/ into every skill that uses them.

Skills install as self-contained directories, so a file two skills need lives once in
shared/ and is copied into each. Edit the copy in shared/, then run this script.

    python3 scripts/sync-shared.py          # copy
    python3 scripts/sync-shared.py --check  # exit 1 when a copy differs
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"


def targets() -> list[tuple[Path, Path]]:
    manifest = json.loads((SHARED / "manifest.json").read_text(encoding="utf-8"))
    return [
        (SHARED / name, ROOT / skill / name)
        for name, skills in manifest["files"].items()
        for skill in skills
    ]


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for source, target in targets():
        if target.exists() and target.read_bytes() == source.read_bytes():
            continue
        if check:
            stale.append(target.relative_to(ROOT))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        print(f"updated {target.relative_to(ROOT)}")
    for path in stale:
        print(f"{path}: differs from shared/; run python3 scripts/sync-shared.py", file=sys.stderr)
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
