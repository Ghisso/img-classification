# Devcontainer Context-Mode and Bubblewrap

## Goal

Add `context-mode` and `bubblewrap` support to the devcontainer so Codex MCP/context hooks can start and sandboxed tooling can create namespaces.

## Changes

- Updated `.devcontainer/Dockerfile` to copy Node.js 22 from `node:22-bookworm-slim` into the CUDA base image.
- Installed `context-mode` globally with npm after Node.js 22 is available.
- Added the Ubuntu `bubblewrap` package.
- Updated `.devcontainer/devcontainer.json` runtime args with `SYS_ADMIN` capability and unconfined seccomp so bubblewrap has the namespace permissions it needs inside Docker.

## Verification

- `python3 -m json.tool .devcontainer/devcontainer.json` passed.
- `git diff --check -- .devcontainer/Dockerfile .devcontainer/devcontainer.json` passed.
- Docker is not installed in this environment, so image build and runtime verification were not available here.

## Follow-up

After rebuilding the devcontainer, verify:

```bash
node --version
npm --version
command -v context-mode
context-mode --version
command -v bwrap
bwrap --version
```

## Follow-up: Restored Deleted Devcontainer Edits

Timestamp: 2026-05-15T23:35:00+09:00

- Recreated `.devcontainer/Dockerfile` and `.devcontainer/devcontainer.json` after the prior devcontainer edits were accidentally malformed/deleted.
- Restored the Node 22 multi-stage copy from `node:22-bookworm-slim`, global `context-mode` install, Ubuntu `bubblewrap` package, and devcontainer `SYS_ADMIN`/unconfined seccomp runtime args.
- Verified `python3 -m json.tool .devcontainer/devcontainer.json` and `git diff --check -- .devcontainer/Dockerfile .devcontainer/devcontainer.json`.
- Verified `docker build -f .devcontainer/Dockerfile -t img-classification-devcontainer-test .` succeeds.
- Verified the built image contains Node `v22.22.3`, npm `10.9.8`, `context-mode` on `PATH`, and `bubblewrap 0.9.0`.
