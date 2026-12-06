# claude-ops

The setup I run Claude Code on. Not the code it writes, the harness around it: which model gets which job, how a big build gets handed off and checked, how research picks its sources, and how unattended jobs run without quietly rotting.

It's mostly Markdown you can read in a few minutes, plus two small scripts. Written for people who already use Claude Code daily and have started to feel the cost, the drift, or the "it said done and it wasn't" problem.

Everything here exists because something broke or burned money. The docs say what.

## Try it in 5 minutes: the review gate

The smallest piece that does something on its own is the `review-gate` agent: a reviewer that starts with fresh context, never trusts the builder's summary, runs your done-condition command itself, and answers SHIP or a numbered FIX-LIST.

```
git clone https://github.com/berober2003/claude-ops
cd claude-ops
mkdir -p ~/.claude/agents
cp agents/review-gate.md ~/.claude/agents/
```

1. Open `~/.claude/agents/review-gate.md` and check the `model:` line. It says `opus`. Set it to the best model you have.
2. Start a Claude Code session in any repo where you just finished some work, and say: `Run the review-gate agent on my last commit. The done condition is: <a test script or make target in this repo>.`
3. Read the verdict. It has to run your command and quote the exit code before it's allowed to say SHIP. No command, and it reports that as a defect instead of passing you.

The command must be a script or standard target that lives in the repo (`pytest`, `npm test`, `make check`). The gate refuses inline shell pasted from a document, on purpose.

Want the whole routing loop? Paste [`routing/POLICY.md`](routing/POLICY.md) into your `~/.claude/CLAUDE.md` and follow [`routing/ONBOARDING.md`](routing/ONBOARDING.md).

## How the pieces fit

```mermaid
flowchart LR
    C[Delegation contract<br/>outcome + done-condition command] --> P[Frontier model<br/>writes a literal plan]
    P --> E[Cheaper models<br/>execute the plan]
    E --> G[Review gate<br/>fresh context, runs the command]
    G -->|SHIP| L[Compound step<br/>write the lesson down]
    G -->|FIX-LIST| E
    L -.->|better CLAUDE.md, skills, contracts| C
```

The expensive model plans and judges. Cheaper ones do the middle. The gate is never the session that built the work. Then the lesson goes into the config so the next session starts smarter.

## What's in the repo

| Path | What it is |
|---|---|
| [`agents/review-gate.md`](agents/review-gate.md) | The installable reviewer agent. |
| [`templates/delegation-contract.md`](templates/delegation-contract.md) | The brief for handing off a big build: outcome, boundaries, hard stops, verification. |
| [`templates/review-gate.md`](templates/review-gate.md) | The gate prompt the agent file is built from. |
| [`routing/POLICY.md`](routing/POLICY.md) | Short always-loaded model and effort routing policy. |
| [`routing/OPERATING-STRATEGY.md`](routing/OPERATING-STRATEGY.md) | The longer manual behind it: which session to open, subagent tiering, effort levels. |
| [`routing/ONBOARDING.md`](routing/ONBOARDING.md) | Setup steps for a team. |
| [`docs/compound-engineering.md`](docs/compound-engineering.md) | Brainstorm, plan, work, review, compound, run as a standing directive. |
| [`docs/research-stack.md`](docs/research-stack.md) | Layered research sources, cheap models for the digging. |
| [`docs/skills-architecture.md`](docs/skills-architecture.md) | How I organize skills so a procedure becomes one sentence. |
| [`docs/job-contract.md`](docs/job-contract.md) | Nine rules for unattended jobs (launchd, cron, headless runs). |
| [`mcp/sync-mcp-servers.py`](mcp/sync-mcp-servers.py) | Keeps one master MCP list in sync across every workspace. |
| [`mcp/mcp-health-check.sh`](mcp/mcp-health-check.sh) | Session-start check for MCP servers that failed silently. |

The two MCP scripts are macOS and Linux friendly, Python 3 and bash, no dependencies. To see the sync script work, copy `mcp/examples/workspaces.json` to `~/.claude/workspaces.json`, point it at your own folders, and run `python3 mcp/sync-mcp-servers.py`.

## The ideas, briefly

**Route by task shape.** Frontier model for the plan and the verdict, mid-tier for executing a written plan, small models for sorting and extraction.

**Plans a cheaper model can execute.** Exact paths, named error behavior, a check per unit. If the plan needs the author in the room, it isn't done.

**The gate is a different session.** Self-review misses what fresh eyes catch. The gate runs the check itself instead of reading the summary.

**Unattended jobs get a contract.** A timeout, a lockfile, a terminal status on every exit path, and "success means the artifact landed", not "exit 0".

**Encode behavior in the harness.** A preference stated in chat evaporates. One written into CLAUDE.md, a skill, a hook or a contract template keeps working.

## What this is not

It's one person's setup, written down. The routing tiers assume model names that will change, so the roles matter more than the names. Some docs mention tools I use (a particular research stack, launchd on macOS) that you may not. Take what fits.

## Author

[Ben Roberts](https://www.benroberts.ai). Operator, AI builder, strategist. The decision framework this feeds is the [B4 Index](https://www.benroberts.ai/explore/), and the write-ups are in [The Build Report](https://www.benroberts.ai/newsletter/). These are my own practices and views.

MIT licensed. Issues and PRs welcome, especially your own failure modes.
