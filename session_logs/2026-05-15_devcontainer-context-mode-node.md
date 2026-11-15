# Devcontainer Context-Mode Node Fix

## Goal

Diagnose the VS Code devcontainer reopen failure after changes to `.devcontainer/devcontainer.json` and `.devcontainer/Dockerfile`.

## Findings

- `Window.log` showed `resolveAuthority(dev-container)` timing out after about 165 seconds, with later `ENOPRO` filesystem-provider errors as fallout.
- The Remote Containers log showed the real failure in the Docker build: `RUN npm install -g context-mode`.
- `context-mode@1.0.135` aborted because Ubuntu 24.04's `apt` package provided Node `18.19.1`; `context-mode` requires Node.js `>=22.5` on Linux.

## Changes

- Removed the `apt` `nodejs`/`npm` path from `.devcontainer/Dockerfile`.
- Copied the official `node:22-bookworm-slim` `/usr/local` Node installation into the image before installing `context-mode`.

## Verification

- `python3 -m json.tool .devcontainer/devcontainer.json` passed.
- `docker build -f .devcontainer/Dockerfile -t img-classification-devcontainer-test .` passed.
- `docker run --rm img-classification-devcontainer-test sh -lc 'node --version && npm --version && command -v context-mode && context-mode --version'` confirmed Node `v22.22.3`, npm `10.9.8`, and `context-mode` on `PATH`.

## Open Questions

- Full VS Code "Rebuild and Reopen in Container" was not launched from the IDE here; the Dockerfile build path now passes.

## Follow-up: HF State Sync

Timestamp: 2026-05-15T21:49:34+09:00

- Clarified that the current session was running in WSL2, not inside the devcontainer; `.devcontainer/post-start.sh` only pulls state when the devcontainer starts and does not push new session logs.
- Confirmed the automatic push path for Codex is the Stop hook in `.codex/hooks.json`, which calls `.claude/hooks/scripts/hf-ai-sync.sh push-state`.
- Confirmed `hf-ai-sync.sh` already sets `UV_CACHE_DIR` to `/tmp/uv-cache` when invoking `uv`, matching the manual command needed in WSL2.
- Increased the HF state sync Stop hook timeout from 30 seconds to 180 seconds in both `.codex/hooks.json` and `.claude/settings.json` so `.claude/session_logs/**`, `.claude/MEMORY.md`, plans, explorations, and quality reports have more time to upload.
- Verified both hook JSON files parse with `python3 -m json.tool`.

## Follow-up: AI Hook Audit

Timestamp: 2026-05-15T15:05:00Z

- Audited hook adapters for OpenAI Codex (`.codex/hooks.json`), Claude Code (`.claude/settings.json`), and GitHub Copilot (`.github/hooks/hooks.json`), plus shared shell hooks under `.claude/hooks/scripts/` and `.devcontainer/post-start.sh`.
- Removed duplicated trailing fragments from `.github/hooks/hooks.json`, `.claude/hooks/scripts/session-log.sh`, and `.claude/hooks/scripts/protect-files.sh`.
- Restored the HF state sync Stop hook timeout to 180 seconds across Codex, Claude Code, and GitHub Copilot adapters.
- Corrected the Codex hook feature flag from `[features] codex_hooks = true` to `[features] hooks = true`.
- Verified all hook JSON files parse, all discovered shell scripts pass `bash -n`, and representative session-log, file-protection, git-protection, run-hook, context-mode self-check, and HF dry-run sync paths work.

## Follow-up: Manual Session Logger Check

Timestamp: 2026-05-16T00:00:00+09:00

- Reproduced the suspected Codex/Claude hook payload mismatch: older log entries showed `unknown-timestamp,event=unknown,target=openai-codex` when Codex startup payloads did not provide Claude-style `timestamp`, `hookEventName`, or `sessionId` fields.
- Confirmed the saved `session-log.sh` now handles Codex-shaped fields when they are present by manually piping a test payload with `event`, `session_id`, `timestamp`, and `source` into `.claude/hooks/scripts/session-log.sh openai-codex`.
- Verified `.claude/session_logs/hooks-sessions.log` appended:
  `2026-05-16T00:00:00.000Z,event=manual-test,target=openai-codex,sessionId=manual-log-check-2026-05-16,source=codex-manual-test`
- Noted that the remaining `unknown-*` lines are historical or from payloads that still lacked fallback fields at the time they were logged.

## Follow-up: Copilot/Claude Hook Path Fix

Timestamp: 2026-05-16T01:01:00+09:00

- Investigated GitHub Copilot hook warnings: `spawn /bin/sh ENOENT`, `/.claude/hooks/scripts/session-log.sh: not found`, and `/.claude/hooks/scripts/context-mode-dispatch.sh: not found`.
- Identified two brittle adapter assumptions: `.github/hooks/hooks.json` depended on `${workspaceFolder}` and relative `.claude/...` commands, while `.claude/settings.json` depended on `$CLAUDE_PROJECT_DIR`; when those variables were empty, commands could resolve to `/.claude/...`.
- Updated `.github/hooks/hooks.json` to call the absolute shared dispatcher `.claude/hooks/scripts/run-hook.sh` with explicit script names and the absolute repository `cwd`.
- Updated `.claude/settings.json` commands to derive `REPO_ROOT` from `${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}` and route through `run-hook.sh`.
- Verified both JSON files parse and validated representative GitHub Copilot and Claude Code session-log invocations; both appended clean entries to `.claude/session_logs/hooks-sessions.log`.

## Follow-up: AI Adapter JSON/Shell Audit

Timestamp: 2026-05-16T01:20:00+09:00

- Audited JSON and shell files under `.claude`, `.github`, `.codex`, `.devcontainer`, and `.vscode`.
- Verified 5 JSON files parse and 8 shell scripts pass `bash -n`.
- Found `.codex/hooks.json` still called shared hook scripts directly through `$(git rev-parse --show-toplevel)/.claude/hooks/scripts/*.sh`.
- Updated `.codex/hooks.json` to use the shared `run-hook.sh` dispatcher with `REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"` fallback, matching the Copilot and Claude adapter strategy.
- Re-ran the audit: `badJson=0`, `badSh=0`, `hookFindings=0`.
- Validated representative Codex session logging; `.claude/session_logs/hooks-sessions.log` appended:
  `2026-05-16T01:20:00.000Z,event=codex-adapter-validation,target=openai-codex,sessionId=codex-adapter-validation,source=codex-validation`
