#!/bin/bash
# MCP Health Check — run at session startup to catch silent failures.
#
# Derives the expected MCP set from the workspace's own .mcp.json (minus
# anything listed in ~/.claude/mcp-exclusions.json). Compares against
# `claude mcp list` output. Also checks for the empty-array trap in
# ~/.claude.json that silently disables every MCP (see sync-mcp-servers.py).

set -u

WORKSPACE_DIR="${CLAUDE_WORKSPACE_DIR:-$PWD}"
WORKSPACE_NAME="$(basename "$WORKSPACE_DIR")"
WORKSPACE_MCP="$WORKSPACE_DIR/.mcp.json"
EXCLUSIONS="$HOME/.claude/mcp-exclusions.json"
MASTER="$HOME/.claude.json"

# Sanity check: empty-array trap in ~/.claude.json (silently disables every MCP).
TRAP=$(python3 - <<PY 2>/dev/null
import json, pathlib
try:
    d = json.loads(pathlib.Path("$MASTER").read_text())
except Exception:
    print(""); raise SystemExit
hits = []
for path, proj in d.get("projects", {}).items():
    if "$WORKSPACE_NAME" not in path:
        continue
    for k in ("enabledMcpjsonServers", "disabledMcpjsonServers"):
        if k in proj and proj[k] == []:
            hits.append(f"{k} (empty array in {path})")
print("|".join(hits))
PY
)

# Derive expected MCPs from workspace .mcp.json minus exclusions.
EXPECTED=$(python3 - <<PY 2>/dev/null
import json, pathlib
ws = pathlib.Path("$WORKSPACE_MCP")
ex = pathlib.Path("$EXCLUSIONS")
if not ws.exists():
    raise SystemExit
mcps = set(json.loads(ws.read_text()).get("mcpServers", {}).keys())
excl = set()
if ex.exists():
    excl = set(json.loads(ex.read_text()).get("$WORKSPACE_NAME", []))
print(" ".join(sorted(mcps - excl)))
PY
)

# Run `claude mcp list` with a hard timeout (macOS has no `timeout`; use a perl
# alarm). If the command itself can't run — non-zero exit, killed by timeout, or
# output that doesn't look like the expected "name: url - status" server list —
# we DO NOT count servers as failed. A check that couldn't run is reported as
# exactly that, never as "every server is down" (the old false-alarm bug).
RC=0
OUTPUT=$(perl -e 'alarm shift @ARGV; exec @ARGV' 60 claude mcp list 2>&1) || RC=$?

# Does the output contain at least one line that looks like a server entry?
# `claude mcp list` prints "<name>: <url-or-cmd> - ✓ Connected" (or a status
# phrase). Header/spinner/error text won't match this, so it's our "parseable"
# signal. Bash 3.2: grep -c, no arrays, no process substitution surprises.
SERVER_LINES=$(printf '%s\n' "$OUTPUT" | grep -cE '.+: .+ - .+' || true)
: "${SERVER_LINES:=0}"

if [ "$RC" -ne 0 ] || [ "$SERVER_LINES" -eq 0 ]; then
    REASON="claude mcp list"
    if [ "$RC" -eq 142 ] || [ "$RC" -eq 124 ]; then
        REASON="${REASON} timed out (>60s)"
    elif [ "$RC" -ne 0 ]; then
        REASON="${REASON} exited $RC"
    else
        REASON="${REASON} returned no parseable server lines"
    fi
    FIRSTLINE=$(printf '%s\n' "$OUTPUT" | grep -vE '^[[:space:]]*$' | head -n 1)
    echo "MCP Health: health check could not run (${REASON})"
    [ -n "$FIRSTLINE" ] && echo "  output: ${FIRSTLINE}"
    echo "  (servers were NOT marked failed — the check itself did not complete)"
    # Skip the FAILED/MISSING counting entirely; fall through to the config-trap
    # sanity check below, which reads files and is independent of `claude`.
    HEALTH_RAN=0
else
    HEALTH_RAN=1
    CONNECTED=0
    FAILED=0
    NEEDS_AUTH=0
    FAILED_NAMES=""

    while IFS= read -r line; do
        [ -z "$line" ] && continue
        case "$line" in
            Checking*) continue ;;
        esac
        # Only lines that look like a server entry participate in the tally.
        printf '%s\n' "$line" | grep -qE '.+: .+ - .+' || continue
        name=$(printf '%s' "$line" | sed 's/:.*//')
        # Match on the status word, not the glyph: `claude mcp list` prints
        # "✔ Connected" / "! Needs authentication" / "✘ Failed to connect".
        # Glyph-matching is brittle (there are two different checkmark codepoints,
        # ✓ U+2713 vs ✔ U+2714 — the old script matched the wrong one and counted
        # every healthy server as failed). Word-matching is stable across glyphs.
        if printf '%s' "$line" | grep -q "Connected"; then
            CONNECTED=$((CONNECTED + 1))
        elif printf '%s' "$line" | grep -q "Needs authentication"; then
            NEEDS_AUTH=$((NEEDS_AUTH + 1))
        else
            FAILED=$((FAILED + 1))
            FAILED_NAMES="${FAILED_NAMES}  - ${name}\n"
        fi
    done <<< "$OUTPUT"

    echo "MCP Health: ${CONNECTED} connected, ${NEEDS_AUTH} need auth, ${FAILED} failed"

    if [ "$FAILED" -gt 0 ]; then
        echo "FAILED SERVERS:"
        printf '%b' "$FAILED_NAMES"
    fi
fi

# MISSING only means something when the check actually ran — otherwise every
# expected server would look "missing" for the same reason the tally was skipped.
if [ "$HEALTH_RAN" -eq 1 ] && [ -n "$EXPECTED" ]; then
    MISSING=""
    for server in $EXPECTED; do
        if ! printf '%s\n' "$OUTPUT" | grep -q "^${server}:"; then
            MISSING="${MISSING}  - ${server}\n"
        fi
    done
    if [ -n "$MISSING" ]; then
        echo "MISSING SERVERS (defined in workspace .mcp.json but not loaded):"
        printf '%b' "$MISSING"
    fi
fi

if [ -n "$TRAP" ]; then
    echo "CONFIG TRAP DETECTED (will silently disable all MCPs):"
    echo "  $TRAP" | tr '|' '\n' | sed 's/^/  /'
    echo "  Fix: run python3 ~/.claude/sync-mcp-servers.py"
fi
