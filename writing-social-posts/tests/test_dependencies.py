"""research.py's inline dependencies and pyproject.toml must list the same packages."""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_inline_metadata_matches_pyproject() -> None:
    script = (ROOT / "skills/writing-social-posts/scripts/research.py").read_text(encoding="utf-8")
    block = re.search(r"^# /// script\n(.*?)^# ///$", script, re.MULTILINE | re.DOTALL)
    assert block, "research.py has no PEP 723 block"
    inline = tomllib.loads("\n".join(line.removeprefix("# ").removeprefix("#") for line in block[1].splitlines()))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert sorted(inline["dependencies"]) == sorted(project["dependencies"])
    assert inline["requires-python"] == project["requires-python"]
