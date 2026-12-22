#!/usr/bin/env python3
"""Check a Claude Code setup for faults that can be proven from files alone.

Reads the global config directory (default ~/.claude) and one project, and prints
one line per finding: severity, location, and what is wrong. Never prints a
secret value, only its file, line, and kind.

    check_setup.py [--project DIR] [--claude-dir DIR] [--no-global]

Checks: settings files that are not valid JSON, hook commands whose script is
missing or not executable, a settings.local.json tracked by git, secrets in
instruction, settings, and memory files, paths named in memory or instructions
that no longer exist, MCP servers whose command is not installed, and skills
that shadow each other or describe the same triggers. It also reads what the
settings say about permissions and hooks: allow rules that auto mode ignores or that
skip its classifier, hook scripts whose exit codes Claude Code cannot read as a block,
a Stop hook that blocks without a loop guard, a sandbox that is off, and instruction
files that shout or run long.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_sessions import KEY_VALUE, SECRET, redact  # noqa: E402

SECRET_KINDS = [
    (r"^gh[pousr]_|^github_pat_", "GitHub token"),
    (r"^sk-", "API key (sk-)"),
    (r"^npm_", "npm token"),
    (r"^xox", "Slack token"),
    (r"^AKIA", "AWS access key id"),
    (r"^eyJ", "JWT"),
]
PATH_IN_TEXT = re.compile(r"`((?:~|/Users|/home|/opt|/usr/local)/[^`\s*?<>]+)`")
STOP = set(
    "about after also and any are asks before both but can code does each etc for from "
    "has have into its make not only other over said says such than that the their them "
    "then there these they this through use used user uses using want wants what when "
    "where which while will with without work your".split()
)

INTERPRETERS = {"bash", "sh", "zsh", "python", "python3", "node", "bun", "deno", "ruby", "npx", "tsx", "uv", "env"}
# Commands that run the command given to them, so the script is one of their arguments.
WRAPPERS = {"exec", "command", "nohup", "nice", "time", "timeout", "sudo"}
SHELL_KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "{"}
SCRIPT_WORD = re.compile(r"\.(sh|py|js|mjs|cjs|ts|rb)$|^(~|\.{1,2})?/")

findings: list[tuple[str, str, str]] = []
PROJECT = Path(".")


def add(severity: str, where: str, what: str) -> None:
    prefix = str(PROJECT) + os.sep
    where = where[len(prefix):] if where.startswith(prefix) else where
    findings.append((severity, redact(where), what))


def kind_of(value: str) -> str:
    for pattern, kind in SECRET_KINDS:
        if re.search(pattern, value):
            return kind
    return "credential"


def scan_secrets(path: Path) -> None:
    try:
        lines = path.read_text(errors="ignore").splitlines()
    except OSError:
        return
    for n, line in enumerate(lines, 1):
        hit = SECRET.search(line)
        if hit:
            add("critical", f"{path}:{n}", f"{kind_of(hit.group(0))} in plain text")
            continue
        kv = KEY_VALUE.search(line)
        if kv and len(line[kv.end(1):kv.end()].strip("\"' ")) >= 12:
            add("critical", f"{path}:{n}", "credential assigned in plain text")


def scan_paths(path: Path, label: str) -> None:
    try:
        lines = path.read_text(errors="ignore").splitlines()
    except OSError:
        return
    for n, line in enumerate(lines, 1):
        for raw in PATH_IN_TEXT.findall(line):
            target = Path(os.path.expanduser(raw.rstrip(".,:;)")))
            if not target.exists():
                add("structural", f"{path}:{n}", f"{label} names `{redact(raw)}`, which does not exist")


def load_json(path: Path):
    try:
        return json.loads(path.read_text())
    except OSError:
        return None
    except ValueError as err:
        add("critical", str(path), f"not valid JSON ({err.msg} at line {err.lineno}); the whole file is ignored")
        return None


def commands_run(command: str) -> list[tuple[str, bool]]:
    """Script-like words a hook command runs, each with whether it runs directly.

    A path that is only an argument, a pattern, a redirect target, or quoted text is
    not run, so an inline hook such as `echo 'use /review'` yields nothing.
    """
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        words = list(lexer)
    except ValueError:
        return []
    found: list[tuple[str, bool]] = []
    state, shell, previous = "command", False, ""
    for word in words:
        if word == ";" and previous in (";;", "in"):
            continue
        if set(word) <= set("();<>|&"):
            state = "argument" if word == ";;" or "<" in word or ">" in word else "command"
        elif state == "command":
            name = os.path.basename(word)
            if name in INTERPRETERS or name in WRAPPERS:
                state, shell = "wrapped", name in ("bash", "sh", "zsh")
            elif word not in SHELL_KEYWORDS and not re.match(r"[A-Za-z_]\w*=", word):
                if SCRIPT_WORD.search(word):
                    found.append((word, True))
                state = "argument"
        elif state == "wrapped":
            if previous in ("-c", "-e", "-m"):
                found += commands_run(word) if shell and previous == "-c" else []
                state = "argument"
            elif SCRIPT_WORD.search(word) and os.path.basename(word) not in INTERPRETERS:
                found.append((word, False))
                state = "argument"
        previous = word
    return found


def resolve(written: str, base: Path) -> Path | None:
    """The file a word in a hook command names, or None when a variable is unknown."""
    token = re.sub(r"\$\{?CLAUDE_PROJECT_DIR\}?", str(PROJECT), written)
    token = os.path.expandvars(os.path.expanduser(token))
    if "$" in token:
        return None
    return Path(token) if os.path.isabs(token) else base / token


def check_hooks(settings: dict, where: Path, base: Path) -> None:
    hooks = settings.get("hooks") if isinstance(settings, dict) else None
    if not isinstance(hooks, dict):
        return
    for event, groups in hooks.items():
        for group in groups if isinstance(groups, list) else []:
            for hook in (group.get("hooks") or []) if isinstance(group, dict) else []:
                cmd = hook.get("command", "") if isinstance(hook, dict) else ""
                for written, direct in dict.fromkeys(commands_run(cmd)):
                    target = resolve(written, base)
                    if target is None:
                        continue
                    shown = redact(written)
                    if not target.exists():
                        add("critical", f"{where} hooks.{event}", f"runs `{shown}`, which does not exist")
                    elif direct and not os.access(target, os.X_OK):
                        add("critical", f"{where} hooks.{event}", f"runs `{shown}` directly, but it is not executable")


settings_seen: list[Path] = []
sandboxed: list[Path] = []

# Auto mode ignores these allow rules, so they grant nothing there.
BROAD_ALLOW = {"Bash", "Bash(*)", "Bash(*:*)"}
# Specific allow rules that skip the auto-mode classifier. Worth a look when they
# push, publish, merge, or delete.
RISKY_ALLOW = (
    "Bash(git push", "Bash(gh pr merge", "Bash(rm ", "Bash(git reset --hard",
    "Bash(git clean", "Bash(npm publish", "Bash(gh release",
)
SHOUTING = re.compile(r"\b(IMPORTANT|MUST|NEVER|ALWAYS|CRITICAL)\b")
SHOUT_MIN_LINES = 3
INSTRUCTION_MAX_LINES = 200


def script_targets(command: str, base: Path) -> list[Path]:
    """Script files that a hook command runs and that exist on disk."""
    targets = (resolve(written, base) for written, _ in commands_run(command))
    return [target for target in targets if target is not None and target.is_file()]


def check_hook_scripts(settings: dict, where: Path, base: Path) -> None:
    """Read each hook script's exit codes the way Claude Code reads them.

    Exit 2 blocks. Any other non-zero exit is a broken hook, and the turn finishes
    anyway. A Stop hook that blocks must also read stop_hook_active, or it can keep
    the session going until Claude Code's eight-block cap.
    """
    hooks = settings.get("hooks") if isinstance(settings, dict) else None
    if not isinstance(hooks, dict):
        return
    for event, groups in hooks.items():
        for group in groups if isinstance(groups, list) else []:
            for hook in (group.get("hooks") or []) if isinstance(group, dict) else []:
                cmd = hook.get("command", "") if isinstance(hook, dict) else ""
                for script in script_targets(cmd, base):
                    try:
                        text = script.read_text(errors="ignore")
                    except OSError:
                        continue
                    codes = set(re.findall(r"\bexit\s+([0-9]+)\b", text))
                    if "2" in codes and event in ("Stop", "SubagentStop") and "stop_hook_active" not in text:
                        add(
                            "structural", f"{where} hooks.{event}",
                            f"`{script.name}` blocks with exit 2 but never reads stop_hook_active, "
                            "so it can keep the session going until the eight-block cap",
                        )
                    if "1" in codes and "2" not in codes:
                        add(
                            "structural", f"{where} hooks.{event}",
                            f"`{script.name}` exits 1 on failure; Claude Code treats that as a broken "
                            "hook and finishes the turn, so exit 2 to send the failure back",
                        )


def check_permissions(settings: dict, where: Path) -> None:
    perms = settings.get("permissions") if isinstance(settings, dict) else None
    allow = perms.get("allow") if isinstance(perms, dict) else None
    for rule in allow if isinstance(allow, list) else []:
        if not isinstance(rule, str):
            continue
        if rule.strip() in BROAD_ALLOW:
            add("structural", str(where), f"allow rule `{rule}` is ignored by auto mode, so it grants nothing there; delete it or narrow it to one command")
        elif rule.startswith(RISKY_ALLOW):
            add("structural", str(where), f"allow rule `{rule}` skips the auto-mode classifier; keep it only if this should run without review")


def check_instruction_style(path: Path) -> None:
    try:
        lines = path.read_text(errors="ignore").splitlines()
    except OSError:
        return
    shouting = [n for n, line in enumerate(lines, 1) if SHOUTING.search(line)]
    if len(shouting) >= SHOUT_MIN_LINES:
        add("minor", f"{path}:{shouting[0]}", f"{len(shouting)} lines use all-caps IMPORTANT, MUST, NEVER, or ALWAYS; give the reason, and make a rule that must hold a deny rule or hook")
    if len(lines) > INSTRUCTION_MAX_LINES:
        add("minor", str(path), f"{len(lines)} lines load into every session; keep what Claude cannot see in the code")


def check_mcp(config: dict, where: Path) -> None:
    servers = config.get("mcpServers") if isinstance(config, dict) else None
    for name, spec in (servers or {}).items():
        cmd = spec.get("command") if isinstance(spec, dict) else None
        if cmd and not shutil.which(os.path.expanduser(cmd)):
            add("structural", f"{where} mcpServers.{name}", f"command `{redact(cmd)}` is not installed or not on PATH")


def skill_description(skill_md: Path) -> str:
    try:
        text = skill_md.read_text(errors="ignore")
    except OSError:
        return ""
    head = text.split("\n---", 2)[0] if text.startswith("---") else ""
    match = re.search(r"^description:\s*(>-?|\|-?)?\s*(.*?)(?=^\w[\w-]*:|\Z)", head, re.S | re.M)
    return " ".join(match.group(2).split()) if match else ""


def check_skills(dirs: list[Path]) -> None:
    seen: dict[str, Path] = {}
    words: dict[str, set[str]] = {}
    for d in dirs:
        for skill_md in sorted(d.glob("*/SKILL.md")):
            name = skill_md.parent.name
            if name in seen and seen[name].resolve() != skill_md.parent.resolve():
                add("structural", str(skill_md.parent), f"skill `{name}` also exists at {redact(str(seen[name]))}; one shadows the other")
                continue
            seen[name] = skill_md.parent
            desc = skill_description(skill_md).lower()
            words[name] = {w for w in re.findall(r"[a-z][a-z-]{3,}", desc) if w not in STOP}
    pairs = []
    for a, b in itertools.combinations(sorted(words), 2):
        wa, wb = words[a], words[b]
        if len(wa) < 6 or len(wb) < 6:
            continue
        score = len(wa & wb) / len(wa | wb)
        if score >= 0.25:
            pairs.append((score, a, b))
    for score, a, b in sorted(pairs, reverse=True)[:8]:
        add("structural", f"skills {a} + {b}", f"descriptions overlap {score:.0%}; check which one should own the shared triggers")


def tracked(project: Path, rel: str) -> bool:
    try:
        out = subprocess.run(["git", "-C", str(project), "ls-files", "--error-unmatch", rel],
                             capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return out.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--claude-dir", default=os.path.expanduser("~/.claude"))
    ap.add_argument("--no-global", action="store_true", help="skip the global config directory")
    args = ap.parse_args()
    global PROJECT
    project = PROJECT = Path(args.project).resolve()
    home = Path(args.claude_dir)

    sources: list[tuple[Path, Path, str]] = []  # settings file, base dir, label
    if not args.no_global:
        sources.append((home / "settings.json", home, "global"))
    for name in ("settings.json", "settings.local.json"):
        sources.append((project / ".claude" / name, project, "project"))
    for path, base, _ in sources:
        if not path.is_file():
            continue
        scan_secrets(path)
        if path.name == "settings.local.json" and tracked(project, ".claude/settings.local.json"):
            add("critical", str(path), "tracked by git; it is meant to be personal and often holds tokens")
        settings = load_json(path)
        if settings is not None:
            settings_seen.append(path)
            sandbox = settings.get("sandbox")
            if isinstance(sandbox, dict) and sandbox.get("enabled") is True:
                sandboxed.append(path)
            check_hooks(settings, path, base)
            check_hook_scripts(settings, path, base)
            check_permissions(settings, path)

    for mcp in [project / ".mcp.json"] + ([] if args.no_global else [home.parent / ".claude.json"]):
        config = load_json(mcp)
        if config is not None:
            check_mcp(config, mcp)

    instructions = [project / n for n in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".claude/CLAUDE.md")]
    if not args.no_global:
        instructions.append(home / "CLAUDE.md")
    for path in instructions:
        if path.is_file():
            scan_secrets(path)
            scan_paths(path, "instructions")
            check_instruction_style(path)

    memory_dirs = [project / ".claude" / "memory"]
    if not args.no_global:
        memory_dirs += sorted(home.glob("projects/*/memory"))
    for d in memory_dirs:
        for path in sorted(d.glob("*.md")):
            scan_secrets(path)
            scan_paths(path, "memory")

    skill_dirs = [project / ".claude" / "skills"]
    if not args.no_global:
        skill_dirs += [home / "skills", home.parent / ".agents" / "skills"]
    check_skills([d for d in skill_dirs if d.is_dir()])

    if settings_seen and not sandboxed:
        add("minor", str(settings_seen[-1]), "sandbox is off in every settings file read; /sandbox turns on OS-level file and network limits")

    order = {"critical": 0, "structural": 1, "minor": 2}
    print(f"=== SETUP CHECK === project: {redact(str(project))}  global: {'no' if args.no_global else redact(str(home))}")
    if not findings:
        print("no findings")
    for severity, where, what in sorted(set(findings), key=lambda f: (order[f[0]], f[1])):
        print(f"[{severity}] {where}: {what}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
