# AI Coding Agent Project Guidance

`.claude/` holds the canonical guidance, skills, agents, hooks, templates, and AI state; do not hand-edit generated target adapters.

**Project:** img-classification
**Python:** 3.12+ | **Package Manager:** uv
**Stack:** Python 3.12+ with uv; adapt framework guidance to the target repository.

## Source Of Truth

- Put repository-specific facts in `.claude/instructions/project-context.instructions.md`; refreshes keep consumer-owned state.
- Follow `.claude/instructions/agent-reporting.instructions.md` for human-facing communication. Reporting rules are output requirements. For every user-facing message, use clear, direct language with short sentences and common precise words. Avoid unnecessary jargon, buzzwords, and idioms. Define uncommon terms when needed, retain precise technical terms, and do not use `caveman full` with the user. Self-check user-facing prose before sending. Compact internal agent handoffs may still use `caveman full`.
- OpenWiki pages are derived context, never authority over source, tests, or policy. Refresh them only per `.claude/skills/knowledge-refresh/SKILL.md`; never hand-edit a generated page or commit OpenWiki's own root snippet.

## Task Lanes

- Read the authoritative Task Lanes decision table in `.claude/instructions/workflow.instructions.md` before acting; it is the sole normative classifier.
- Read-only/reporting work and an explicit one-file low-risk edit with no commit or PR stay with the main agent. Standard and control-plane/high-risk work, including all commit/PR work, use `orchestrator -> [planner when needed] -> coder -> focused/fast verification -> reviewer -> closeout`.
- Audited typo commit bypasses are recovery exceptions, never lane classification.

## Required Lifecycle

`PRE-FLIGHT -> BRANCH -> PLAN WHEN NEEDED -> IMPLEMENT -> VERIFY -> REVIEW -> CLOSEOUT -> COMMIT -> PUSH`

- Before non-trivial work, search `.claude/MEMORY.md` with `rg -F` for the task's area tags (for example `[LEARN:installer]`) and keywords and read the matching entries. Save the approved plan under `.claude/plans/` and create one `<plan_name>_implementation` branch from a clean `dev` branch.
- Load `.claude/skills/ponytail/SKILL.md` in `full` mode before every coding task. Search and reuse before adding code.
- CLOSEOUT updates required documentation and final plan/log/learning state, explicitly stages intended files, persists findings; follow `.claude/instructions/closeout.instructions.md` step by step.
- Commit a completed small plan only after `verify phase` reports PASS, critical and major findings are zero, the review gate is `PASS` with no open request, and the closeout session log is complete.
- After every successful outer-repository commit, the orchestrator attempts one normal non-force push to the branch upstream when configured, otherwise `origin`, with `GIT_TERMINAL_PROMPT=0`. A missing remote or authentication/network failure is a warning. This does not apply to nested `.claude` AI-state sync, PR creation, or merges; the user owns PR and merge decisions.

## Exact Commands

```bash
uv sync
uv run pytest tests/ -q --tb=short
uv run mypy src/ --ignore-missing-imports --explicit-package-bases
uv run ruff check src/ tests/
uv run ruff format --check src/ tests/
```

Use `uv run` for all Python tooling; never bare `python`, `pip`, `pytest`, `mypy`, or `ruff`.

## Safety And Control Plane

- Keep hook guardrails enabled. Never hand-edit `.env*`, private keys, credentials, secret-bearing files, or `uv.lock`; never run destructive Git commands such as force-push, hard reset, or cleaning untracked files without explicit safe authorization.
- Control-plane files include root guidance (`CLAUDE.md`, `AGENTS.md`), `.claude/hooks/`, `.claude/settings.json`, `.github/hooks/`, `.codex/`, `.agents/`, `.mcp.json`, `.vscode/mcp.json`, and `.devcontainer/`. They require a full plan and `code`, `architecture`, `security`, `tests`, and `ponytail` review profiles.

## Map

- Policies: `.claude/instructions/<name>.instructions.md` for `workspace`, `workflow`, `closeout`, `quality-and-testing`, and `tool-routing` (choose retrieval tools by it).
- Skills: `.claude/skills/<name>/SKILL.md`. Agents: `.claude/agents/`. Hook scripts: `.claude/hooks/scripts/`.

## Target Runtime

Codex uses `.codex/config.toml`, `.codex/hooks.json`, and `.codex/agents/*.toml` as native adapters. Google Antigravity uses `.agents/agents/`, `.agents/skills/`, and `.agents/mcp_config.json`.

## Google Antigravity Default-Agent Contract

Google Antigravity's native default agent is the main-thread orchestrator. Before complex work, read and follow `.agents/agents/orchestrator/agent.md`; delegate only to the custom specialists in `.agents/agents/`.
