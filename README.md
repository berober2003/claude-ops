# claude-ops

The operating system I run Claude Code on. Not the code it writes — the
harness around it: which model gets which job, how big work gets delegated
and verified, how research layers its sources, how skills turn procedures
into one-sentence requests, and how unattended jobs run without silently
rotting. Extracted from a real setup: three workspaces, ~25 skills, 20+ MCP
servers, and an automation fleet that runs my day whether I'm at the keyboard
or not.

Everything here exists because something broke or burned money. The docs say
what.

## The system

### [Model & Effort Routing](routing/) — installable kit

Route by task shape, not habit. Frontier models for strategy, synthesis, and
final review — the two points where intelligence compounds. Mid-tier models
for executing written plans. Small models for mechanical work. This one ships
as a five-minute installable kit, the same one I hand to coworkers:
[`routing/ONBOARDING.md`](routing/ONBOARDING.md) (setup),
[`routing/POLICY.md`](routing/POLICY.md) (the always-loaded policy block you
paste into `~/.claude/CLAUDE.md`), and
[`routing/OPERATING-STRATEGY.md`](routing/OPERATING-STRATEGY.md) (the full
manual: the session-choice test, the bridge rule, subagent tiering, effort
levels, routing cards).

### [Delegation & the Review Gate](templates/delegation-contract.md)

Big autonomous builds get a filled contract — outcome with a machine-checkable
done-condition command, boundaries, hard stops, verification cadence — and
end at the [review gate](agents/review-gate.md): a fresh-context reviewer
that never trusts the builder's summary, audits every "done" claim for
evidence, runs the done-condition command itself, and returns SHIP or a
file-anchored FIX-LIST. The gate must never be the session that built. That's
the whole point.

### [Compound Engineering — Always On](docs/compound-engineering.md)

Every unit of work improves the system that does the work. The
brainstorm → plan → work → review → compound loop runs on all non-trivial dev
tasks as a standing directive (via Every's
[compound-engineering plugin](https://github.com/EveryInc/compound-engineering)),
with 80% of the effort in planning and review. The compound step — encoding
lessons where future sessions read them — is the one most people skip and the
reason the whole thing works.

### [The Research Stack](docs/research-stack.md)

Layered sources in order of what each is good at: curated expert library →
your own knowledge base → Perplexity → Firecrawl → raw web search. Research
agents run on cheap models; the frontier model gets the synthesis. Every
public-facing claim carries a verified source. Research is a durable asset,
saved where reruns can diff instead of redo.

### [Skills Architecture](docs/skills-architecture.md)

~25 skills as a library, not a pile: model-agnostic specs, descriptions
written as triggers, pipelines with human gates encoded in the skill text
itself, and standing directives for the ones that apply to everything.

### [The Job Contract](docs/job-contract.md)

Nine rules for unattended automation (launchd/cron/headless model runs):
local-canonical paths, one wrapper with timeout + lockfile + guaranteed
terminal status, "success means delivery, not exit 0", quota-hit ≠ failure,
injection containment for model jobs reading third-party content. Each rule
is a postmortem compressed to a paragraph.

### [MCP Management](mcp/)

The plumbing layer: [`sync-mcp-servers.py`](mcp/sync-mcp-servers.py) makes
`~/.claude.json` the single source of truth across every workspace (with
per-workspace scoping, and a fix for the empty-array trap that silently
disables all MCPs), and [`mcp-health-check.sh`](mcp/mcp-health-check.sh)
catches silent server failures at session start without ever crying wolf.

## The one meta-rule

Encode behavior in the harness, not in your memory. A preference stated in
chat evaporates; a directive in CLAUDE.md, a trigger-worded skill, a hook, or
a contract template compounds. After any correction, the lesson gets written
into the config the same session — the goal is a system that never makes the
same mistake twice, even when you forget you ever made it once.

## Who's behind this

I'm [Ben Roberts](https://www.benroberts.ai) — CMTO by day, building an
AI-run operating layer for everything else. This repo is the harness slice of
that. The decision framework it feeds is the
[B4 Index](https://www.benroberts.ai/explore/); the write-ups are in
[The Build Report](https://www.benroberts.ai/newsletter/).

MIT licensed. Issues and PRs welcome, especially your own failure modes.
