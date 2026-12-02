# agent-health

Audits how your coding agent is set up and how it has actually been working: instruction
files, settings, hooks, MCP servers, memory, installed skills, and the session transcripts
behind them. Every finding comes with evidence and a fix you can paste. It changes nothing.

```bash
npx skills add anolilab/skills --skill agent-health
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install agent-health@anolilab
```

## Using it

**"Check my agent setup"** or **"audit my Claude Code config"**
Runs the bundled setup check, reads every instruction and settings file (global first,
then the project), and reports what is broken or contradictory.

**"Why does the agent keep ignoring my instructions?"**
Looks for instructions that never load (an `AGENTS.md` shadowed by a `CLAUDE.md`, say),
rules that contradict each other, and memory that points at files that no longer exist.

**"How did the last weeks of agent work go?"**
Reads the session transcripts for repeated tool errors, blocked commands, hooks that keep
firing, subagents on the wrong model, corrections you had to make, and prompts you keep
repeating.

## What it checks

From files, with `scripts/check_setup.py`:

- settings that are not valid JSON, hooks whose script is missing or not executable
- a tracked `settings.local.json`, and secrets in settings, instructions, or memory
  (reported by file, line, and kind, never the value)
- paths named in memory or instructions that no longer exist
- MCP servers whose command is not installed
- skills with the same name in two places, or near-identical descriptions

From behaviour, with `scripts/audit_sessions.py`: tool errors, blocked commands, hook
churn, subagent models and errors, PR wake-ups, user corrections, and repeated prompts.

Both scripts need only Python 3. Pass `--no-global` to `check_setup.py` to leave
`~/.claude` out.

## What it will not do

- Change any file. Every fix is a suggestion you paste yourself.
- Check your application's health, hunt bugs, or review a PR.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
