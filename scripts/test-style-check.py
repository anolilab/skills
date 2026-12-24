#!/usr/bin/env python3
"""Checks which habits style_check.py reports, and which prose it leaves alone."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "shared/scripts/style_check.py"

# (language, text, findings it must report as (level, code)). An empty set means no finding at all.
STOCK = {("error", "stock-phrase")}
REVEAL = {("error", "contrast-reveal")}
SPLIT = {("warn", "split-reveal")}
SIGN_OFF = {("warn", "sign-off")}
CASES = [
    ("en", "Great question! Here is how it works.", STOCK),
    ("en", "- **Great question!** Here is how it works.", STOCK),
    ("en", "Certainly! The cache is rebuilt.", STOCK),
    ("en", "You're absolutely right about the key.", STOCK),
    ("en", "As an AI language model, I cannot verify this.", STOCK),
    ("en", "As an AI, I cannot verify this.", STOCK),
    ("en", "Here's a comprehensive breakdown of the flags.", STOCK),
    ("en", "This isn't merely a rename, it's a new contract.", REVEAL),
    ("en", "The cache is not the problem. It's the lock.", SPLIT),
    ("en", "Let me know if you have further questions.", SIGN_OFF),
    ("de", "Tolle Frage! So funktioniert es.", STOCK),
    ("de", "Als KI kann ich das nicht prüfen.", STOCK),
    ("de", "Lass mich wissen, wenn du Fragen hast.", SIGN_OFF),
    ("de", "Der Cache ist nicht das Problem. Es ist die Sperre.", SPLIT),
    ("en", "She called it a great question, then moved on.", set()),
    ("en", "That is a\ngreat question, and nobody asked it.", set()),
    ("en", "Certainly, the cache is rebuilt on start.", set()),
    ("en", "We trained it as a language model on support tickets.", set()),
    ("de", "Wir setzen es als KI-Modell im Support ein.", set()),
    ("en", "Here is a quick overview of the three plans.", set()),
    ("en", "If the file isn't there, it is created on first run.", set()),
    ("en", "When the cache is not warm, it is rebuilt from disk.", set()),
    ("de", "Wenn die Datei nicht da ist. Das ist der Normalfall.", set()),
    ("en", "You can't skip this step. It's the law.", set()),
    ("en", "> As an AI, I cannot say. I hope this helps!", set()),
    ("en", '> She said "stop.\n\nIn conclusion, it works.\n\nThe "end" is near.', STOCK),
    ("en", 'Avoid "I hope this helps" in a post.', set()),
    # Block boundaries: headings and list items need no blank line, wrapped prose is one block.
    ("en", "- An ordinary item.\n- Great question! Here is how it works.", STOCK),
    ("en", "Intro line\n## A heading\nGreat question! Here is how it works.", STOCK),
    ("en", "1. Certainly! The cache is rebuilt.", STOCK),
    ("en", "That is a \ngreat question, and nobody asked it.", set()),
    ("en", "The cache is not the problem.\nIt's the lock.", SPLIT),
    ("de", "Der Cache ist nicht das Problem.\nEs ist die Sperre.", SPLIT),
    ("en", "> A quoted reply begins here\nAs an AI, I cannot verify this.", set()),
    ("en", "> A quoted reply.\n>\nAs an AI, I cannot verify this.", STOCK),
    ("en", "- If a file exists, read it\n- The cache is not a database, it is a queue.", REVEAL),
    ("en", "The system we built when traffic grew is not a cache, it is a queue.", REVEAL),
    ("en", "The request fails if the token is not valid, it is then refreshed.", set()),
    ("en", "If, as expected, the file isn't there, it is created.", set()),
    ("en", "The parser is not the\nproblem. It is the cache.", SPLIT),
    ("de", "Der Parser ist nicht das\nProblem. Es ist die Sperre.", SPLIT),
    ("en", "> A quotation.\n***\nIn conclusion, the cache works.", STOCK),
    ("en", "#Caching raises a\ngreat question, but the answer is simple.", set()),
    ("en", "# Caching\nGreat question! Here is how it works.", STOCK),
    ("en", "\nGreat question! Here is how it works.", STOCK),
    ("en", "1) When the cache is not warm, it is rebuilt from disk.", set()),
    ("en", "If needed, retry; separately, the cache is not a database, it is a queue.", REVEAL),
    ("en", "If the cache is not warm, it is rebuilt.", set()),
    ("en", "- The key is not\n- the value, it is the index.", set()),
    ("en", "#\tGreat question! Here is how it works.", STOCK),
    ("en", "- As an AI\n  language model, I cannot verify this.", STOCK),
    ("en", "- Let me know if you have\n  further questions.", SIGN_OFF),
    ("en", "If the name contains &amp; and it is not valid, it is rejected.", set()),
]


def codes(folder: Path, lang: str, text: str) -> Counter[tuple[str, str]]:
    path = folder / "case.md"
    path.write_text(text + "\n", encoding="utf-8")
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "--lang", lang, "--format", "json", "--languagetool", "", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return Counter((finding["level"], finding["code"]) for finding in json.loads(run.stdout)[0]["findings"])


def main() -> int:
    failed = 0
    with tempfile.TemporaryDirectory() as folder:
        for lang, text, expected in CASES:
            got = codes(Path(folder), lang, text)
            if got != Counter(expected):
                failed += 1
                print(f"{lang} {text!r}: expected {sorted(expected)}, got {sorted(got.elements())}")
    print(f"{len(CASES) - failed} of {len(CASES)} style check cases pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
