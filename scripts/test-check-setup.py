#!/usr/bin/env python3
"""Checks what check_setup.py says about hook commands.

Each case writes one hook into a throwaway project and compares the scripts reported as
missing or not executable with the expected ones.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "agent-health/skills/agent-health/scripts/check_setup.py"

# (hook command, scripts it should report). ok.sh is executable, plain.sh is not.
CASES = [
    # Inline commands run no script, whatever paths they mention.
    ("echo 'Use the /domain skill first'", []),
    ("echo Use the /domain skill first", []),
    ("if pwd | grep -q '/work/'; then echo hi; fi", []),
    ('case "$PWD" in */team/*) echo "see /review and notes.py";; esac', []),
    ("case x in\n  /a) echo one;;\n  /b) echo two;;\nesac", []),
    ("git remote -v 2>/missing/log | grep -q team || true", []),
    ("python3 -c 'print(\"/missing/x.py\")'", []),
    ("echo 'unbalanced", []),
    # Scripts that exist and can run.
    ("./ok.sh", []),
    ('"$CLAUDE_PROJECT_DIR"/ok.sh --flag /missing/arg', []),
    ("bash ./plain.sh", []),
    ("$UNKNOWN_DIR/gone.sh", []),
    # Broken hooks.
    ("./gone.sh", ["./gone.sh"]),
    ("./plain.sh", ["./plain.sh"]),
    ("/missing/tool --check", ["/missing/tool"]),
    ("python3 -I /missing/x.py", ["/missing/x.py"]),
    ("/usr/bin/env bash ./gone.sh", ["./gone.sh"]),
    ("timeout 10 ./gone.sh", ["./gone.sh"]),
    ("MODE=fast ./gone.sh", ["./gone.sh"]),
    ("bash -c './gone.sh --flag'", ["./gone.sh"]),
    ("cd /tmp && ./ok.sh; ./gone.sh | cat", ["./gone.sh"]),
    ("if true; then ./gone.sh; fi", ["./gone.sh"]),
    ("./gone.sh; ./also-gone.sh", ["./gone.sh", "./also-gone.sh"]),
]


def reported(command: str) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp).resolve()
        for name, mode in (("ok.sh", 0o755), ("plain.sh", 0o644)):
            (project / name).write_text("exit 0\n")
            (project / name).chmod(mode)
        (project / ".claude").mkdir()
        hooks = {"SessionStart": [{"hooks": [{"type": "command", "command": command}]}]}
        (project / ".claude/settings.json").write_text(json.dumps({"hooks": hooks}))
        run = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--project", str(project), "--no-global"],
            capture_output=True, text=True, check=False,
        )
        if run.stderr:
            return [run.stderr.strip()]
        return re.findall(r"hooks\.SessionStart: runs `([^`]+)`", run.stdout)


def main() -> int:
    failures = 0
    for command, expected in CASES:
        got = reported(command)
        if sorted(got) != sorted(expected):
            failures += 1
            print(f"FAIL - {command!r}: expected {expected}, got {got}", file=sys.stderr)
    print(f"{len(CASES) - failures} of {len(CASES)} hook cases passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
