# claude-ops

The operating layer I run Claude Code on. Not a framework — a small set of
scripts and hard-won rules extracted from a real setup: three workspaces, 20+
MCP servers, and a fleet of unattended jobs that run my day whether I'm at the
keyboard or not.

Everything here exists because something broke. The comments say what broke.

## What's here

### `sync-mcp-servers.py` — one master MCP config, mirrored everywhere

Claude Code reads MCP servers per-workspace. If you work across multiple
workspaces, keeping their `.mcp.json` files in sync by hand fails within a
week. This script makes `~/.claude.json` the single source of truth:

- Define every MCP server once, in the master file.
- List your workspaces in `~/.claude/workspaces.json`.
- Scope servers per workspace with `~/.claude/mcp-exclusions.json` (your
  restaurant POS server doesn't belong in your day-job workspace).
- Run it from a SessionStart hook so it self-heals every session.

It also defuses a nasty trap: an *empty* `enabledMcpjsonServers: []` array in
`~/.claude.json` reads as "the user trusted zero servers" and silently disables
every MCP in that workspace. This cost me weeks of confusion. The script scrubs
it on every run.

```jsonc
// ~/.claude/settings.json
{
  "hooks": {
    "SessionStart": [
      { "hooks": [{ "type": "command", "command": "python3 ~/.claude/sync-mcp-servers.py" }] }
    ]
  }
}
```

### `mcp-health-check.sh` — catch silent MCP failures at startup

Derives the expected server set from the workspace's own `.mcp.json` (minus
exclusions), compares against `claude mcp list`, and reports connected / needs
auth / failed / missing. Two details earned their keep:

- If the check itself can't run (timeout, bad exit, unparseable output), it
  says exactly that instead of reporting every server down. A broken check
  that cries "all failed" trains you to ignore it.
- Status is matched on words, not glyphs. There are two different checkmark
  codepoints (✓ U+2713 vs ✔ U+2714), and matching the wrong one once counted
  every healthy server as failed.

### `docs/job-contract.md` — rules for unattended jobs

Nine rules for running launchd/cron/headless-model jobs that don't silently
rot: local-canonical paths (cloud-sync folders deadlock background jobs), one
wrapper with timeout + lockfile + guaranteed terminal status, "success means
delivery, not exit 0", quota-hit ≠ failure, and injection containment for any
model job that reads third-party content. Each rule is a postmortem compressed
to a paragraph.

## Setup

```bash
git clone https://github.com/berober2003/claude-ops
cp claude-ops/sync-mcp-servers.py claude-ops/mcp-health-check.sh ~/.claude/
cp claude-ops/examples/workspaces.json ~/.claude/workspaces.json      # edit paths
cp claude-ops/examples/mcp-exclusions.json ~/.claude/mcp-exclusions.json  # edit scoping
python3 ~/.claude/sync-mcp-servers.py
```

Requirements: macOS or Linux, Python 3.9+, Claude Code CLI.

## Who's behind this

I'm [Ben Roberts](https://www.benroberts.ai) — CMTO by day, building an AI-run
operating layer for everything else. This repo is the infrastructure slice of
that. The decision framework it feeds is the
[B4 Index](https://www.benroberts.ai/explore/).

MIT licensed. Issues and PRs welcome, especially your own failure modes.
