#!/usr/bin/env python3
"""
Sync MCP servers from ~/.claude.json (master list) into every workspace .mcp.json.

Claude Code reads MCP configs per-workspace, so servers registered only in
~/.claude.json are not active in a workspace unless they also live in that
workspace's .mcp.json (and its project block). This script makes ~/.claude.json
the single source of truth and mirrors it everywhere.

Behavior:
- Master list lives in ~/.claude.json under mcpServers.
- Workspace paths live in ~/.claude/workspaces.json (see examples/workspaces.json):
  a JSON array of absolute workspace directory paths.
- Per-workspace exclusions live in ~/.claude/mcp-exclusions.json, keyed by workspace
  folder name (see examples/mcp-exclusions.json). Excluded entries are skipped on
  sync AND removed if they exist in the workspace file.
- Workspace-only additions (entries present in workspace but not in master) are
  preserved regardless.
- Each workspace's project entry in ~/.claude.json gets enableAllProjectMcpServers=true
  re-asserted, so .mcp.json servers auto-approve on session start instead of requiring
  the user to re-run /mcp each session.

Run at session start via a SessionStart hook, or manually.
"""

import json
import sys
from pathlib import Path

MASTER_PATH = Path.home() / ".claude.json"
EXCLUSIONS_PATH = Path.home() / ".claude" / "mcp-exclusions.json"
WORKSPACES_PATH = Path.home() / ".claude" / "workspaces.json"


def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as e:
        print(f"  ! {path.name} is invalid JSON: {e}", file=sys.stderr)
        return {}


def load_workspaces() -> list[Path]:
    if not WORKSPACES_PATH.exists():
        print(
            f"MCP sync: {WORKSPACES_PATH} not found — create it as a JSON array of "
            "absolute workspace paths (see examples/workspaces.json)",
            file=sys.stderr,
        )
        return []
    raw = json.loads(WORKSPACES_PATH.read_text())
    return [Path(p).expanduser() / ".mcp.json" for p in raw]


def load_exclusions() -> dict:
    data = load_json(EXCLUSIONS_PATH)
    return {k: set(v) for k, v in data.items() if not k.startswith("_")}


def sync_workspace(master_mcps: dict, ws_path: Path, excluded: set[str]) -> tuple[list, list, list]:
    ws = load_json(ws_path)
    if "mcpServers" not in ws:
        ws["mcpServers"] = {}
    ws_mcps = ws["mcpServers"]

    added = []
    updated = []
    removed = []

    for name in list(ws_mcps.keys()):
        if name in excluded:
            del ws_mcps[name]
            removed.append(name)

    for name, cfg in master_mcps.items():
        if name in excluded:
            continue
        if name not in ws_mcps:
            ws_mcps[name] = cfg
            added.append(name)
        elif ws_mcps[name] != cfg:
            ws_mcps[name] = cfg
            updated.append(name)

    if added or updated or removed:
        ws_path.write_text(json.dumps(ws, indent=2) + "\n")

    return added, updated, removed


def ensure_project_approval(master: dict, workspace_dirs: list[Path]) -> list[str]:
    """Re-assert enableAllProjectMcpServers=true for each workspace in ~/.claude.json.

    Claude Code requires project-scoped MCP servers to be approved per workspace. The
    /mcp command approves them for the current session but does not always persist
    the approval. We force-persist it here so servers auto-start every session.

    Also scrub empty enabledMcpjsonServers/disabledMcpjsonServers arrays. When these
    are present and empty, Claude Code interprets them as 'user explicitly trusted
    zero servers' and silently disables every MCP, overriding the master flag.
    This single failure mode can silently break MCP loading in a workspace for
    weeks despite the master flag being correctly set.
    """
    projects = master.setdefault("projects", {})
    flipped = []
    for ws_dir in workspace_dirs:
        key = str(ws_dir)
        proj = projects.setdefault(key, {})
        if proj.get("enableAllProjectMcpServers") is not True:
            proj["enableAllProjectMcpServers"] = True
            flipped.append(ws_dir.name)
        for override_key in ("enabledMcpjsonServers", "disabledMcpjsonServers"):
            if override_key in proj and proj[override_key] == []:
                del proj[override_key]
                flipped.append(f"{ws_dir.name} (scrubbed empty {override_key})")
    return flipped


def sync_project_mcp_servers(
    master: dict,
    master_mcps: dict,
    workspace_dirs: list[Path],
    exclusions: dict,
) -> list[str]:
    """Mirror master mcpServers into each projects.<path>.mcpServers block.

    Claude Code reads MCPs from the project-specific ``projects.<path>.mcpServers``
    block inside ~/.claude.json in addition to the workspace's .mcp.json. Syncing
    only to .mcp.json can leave newly-added master MCPs invisible. Mirror to both
    places so either source works.
    """
    projects = master.setdefault("projects", {})
    affected = []
    for ws_dir in workspace_dirs:
        key = str(ws_dir)
        proj = projects.setdefault(key, {})
        excluded = exclusions.get(ws_dir.name, set())
        proj_mcps = proj.setdefault("mcpServers", {})

        changed = False
        # Remove excluded entries
        for name in list(proj_mcps.keys()):
            if name in excluded:
                del proj_mcps[name]
                changed = True
        # Add/update from master
        for name, cfg in master_mcps.items():
            if name in excluded:
                continue
            if proj_mcps.get(name) != cfg:
                proj_mcps[name] = cfg
                changed = True
        if changed:
            affected.append(ws_dir.name)
    return affected


def main() -> int:
    master = load_json(MASTER_PATH)
    master_mcps = master.get("mcpServers", {})

    if not master_mcps:
        print("MCP sync: no master entries in ~/.claude.json, nothing to do")
        return 0

    workspaces = load_workspaces()
    if not workspaces:
        return 1

    exclusions = load_exclusions()
    any_changes = False
    print(f"MCP sync: {len(master_mcps)} master entries")

    workspace_dirs = [ws.parent for ws in workspaces if ws.parent.exists()]
    flipped = ensure_project_approval(master, workspace_dirs)
    synced_project_blocks = sync_project_mcp_servers(
        master, master_mcps, workspace_dirs, exclusions
    )
    if flipped or synced_project_blocks:
        MASTER_PATH.write_text(json.dumps(master, indent=2))
        if flipped:
            print(f"  * re-asserted enableAllProjectMcpServers=true for: {', '.join(flipped)}")
        if synced_project_blocks:
            print(
                f"  * synced project mcpServers block for: {', '.join(synced_project_blocks)}"
            )

    for ws_path in workspaces:
        if not ws_path.parent.exists():
            print(f"  - {ws_path.parent.name}: workspace folder missing, skipping")
            continue

        ws_label = ws_path.parent.name
        excluded = exclusions.get(ws_label, set())
        added, updated, removed = sync_workspace(master_mcps, ws_path, excluded)

        if added or updated or removed:
            any_changes = True
            parts = []
            if added:
                parts.append(f"+{len(added)} ({', '.join(added)})")
            if updated:
                parts.append(f"~{len(updated)} ({', '.join(updated)})")
            if removed:
                parts.append(f"-{len(removed)} ({', '.join(removed)})")
            excl_note = f" [excluded: {', '.join(sorted(excluded))}]" if excluded else ""
            print(f"  - {ws_label}: {'; '.join(parts)}{excl_note}")
        else:
            excl_note = f" [excluded: {', '.join(sorted(excluded))}]" if excluded else ""
            print(f"  - {ws_label}: current{excl_note}")

    if any_changes:
        print("MCP sync: changes take effect next session")
    return 0


if __name__ == "__main__":
    sys.exit(main())
