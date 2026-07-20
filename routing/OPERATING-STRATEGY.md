# Operating Strategy — Model Routing & the Delegation Loop

The full manual behind `POLICY.md`. The policy is the always-loaded short version; this is the "how it actually works" reference.

## The loop in one picture

```
You: goal + delegation contract
   → Frontier session: scope, plan, decide
      → Plan artifact (literal, cheap-model-executable)
         → Execution: Mid-tier session or subagent
         → Mechanical bits: cheap subagents
            → review-gate agent (fresh context, frontier, read-only)
               → SHIP → done + capture lessons
               → FIX-LIST → back to execution
```

The frontier model is expensive and smart; mid-tier is cheap and reliable with a good spec; the cheap tier is nearly free and fine for mechanical work. The loop puts the frontier model at the two points where intelligence compounds — the plan and the verdict — and keeps it out of the middle, where a spec is all that's needed.

## Question 1: Which session do I open?

The test is **job legibility, not model loyalty.**

**Open a frontier session when the shape of the work is unknown.** You can't describe what good looks like yet, the answer crosses domains, review would be hard, or being directionally wrong costs hours. Strategy, architecture, ambiguous multi-threaded requests, anything where the first job is figuring out what the artifact even is. Also: final review of big work.

**Open a mid-tier session when the artifact is familiar.** You know what good looks like and can check it fast. Executing an existing plan, routine content from a template, data cleanup, standard code changes. This is most of the workday.

Rule of thumb: if your first message would be a question or a "figure out…", it's a frontier session. If it's an instruction pointing at a plan or a known shape, it's an execution session.

One more frontier trigger: the weekly-ish planning conversation. Bring the messy pile ("here's what's going on, what should we do"), leave with delegation contracts and plans other sessions execute all week.

## Question 2: How does subagent tiering work inside one session?

Any session can spawn subagents on cheaper (or more expensive) models. You don't switch sessions for this — the session routes per task:

- **Model override on a subagent.** The Agent tool takes a `model` parameter. Just say it: "dispatch that to a Haiku subagent."
- **Custom agents.** Files in `~/.claude/agents/` become named agent types with their own model pin. The `review-gate` agent works this way — it registers mid-session, no restart.
- **Workflows.** Multi-agent orchestration (loops/fan-out) behind an explicit opt-in — say "use a workflow." Per-agent model and effort overrides apply there too.

A frontier session that plans can also *dispatch* the cheap execution without you opening a second session.

## Question 3: How does the plan hand off between people or accounts?

The **plan artifact is the handoff object.** Every Claude Code session on a given machine reads the same `~/.claude/` (or the same project `.claude/`) — the policy, templates, and agents. So the handoff is:

1. Frontier session produces the plan artifact — literal steps, exact paths (the bridge rule).
2. Whoever executes points a session at the plan: `/goal` with the plan path, or "execute <plan> to its Definition of Done."
3. The executing session inherits the same scaffolding, including the routing policy and the review-gate agent.
4. The gate runs at the end.

If the plan can't be executed without the conversation that produced it, the plan wasn't literal enough — that's a plan defect, send it back.

Caveat: scaffolding sharing is per-machine (or per-repo via a project `.claude/`). A session on a different machine sees none of your `~/.claude/` — for those, the plan file in a shared repo/drive is the only shared surface. This is exactly why the team version lives in a git repo.

## Question 4: How does the review gate run?

One call, any session, after execution finishes:

> "Run the review gate on [work products] against [plan/contract path]."

That spawns the `review-gate` agent — fresh context, frontier tier, read-only. It verifies the Definition of Done against the actual artifacts (never the builder's summary), audits every "done" claim for evidence, checks scope drift, hunts silent failures, runs the named done-condition command, and returns **SHIP** or a numbered, file-anchored **FIX-LIST**. Fix-list items go back to the execution tier; the gate re-runs after.

Two composition notes: for code diffs, a code-level review (`/code-review` or `ce-code-review`) still runs alongside the gate — the gate checks plan-conformance and deliverable quality, the code review checks code defects; big builds get both. And the gate must never be the session that built — that's the whole point of fresh context.

## Question 5: How do I pick effort levels?

| Effort | Use for | Skip when |
|---|---|---|
| low | Formatting, classification, quick rewrites | Anything with hidden dependencies |
| medium | Interactive routine work — the sleeper: near-high quality, cheaper and faster | The output drives a major decision |
| high | Serious supervised work — default for real builds and reviews | You just need a quick answer |
| xhigh | Decision-critical passes: final review before an expensive commitment | Routine work, tight budget |
| max | Rarely, supervised only — unstable runtime and output variance | Ever unattended |

## Routing cards — recurring artifacts

For recurring artifacts (a weekly content run, a newsletter issue, a research
brief), write a five-field routing card once instead of re-deciding the route
every time: **source material, output shape, route, review checklist,
escalation.** The escalation line is the one that earns the card — it names
the moment the cheap route stops being cheap ("new content *strategy* →
frontier session first; the skill executes what strategy decided").

## One hard-won cost rule

**Research agent fleets run on mid-tier models or below, never the frontier
tier.** A fan-out of frontier subagents burns a spend limit shockingly fast,
and gathering doesn't need the expensive model — synthesis does. Route the
fan-out cheap; bring the results back to the frontier session for the "so
what."

## Design principles (why it's built this way)

- **Skills stay single-version and model-agnostic** — a skill is a spec, useful to every tier. The model-varying layer is the routing table and the briefing style, not the skill.
- **Durable artifacts are role-named, not model-named** ("review-gate," not "fable-reviewer") so they survive model and price changes.
- **The roles survive; only which model fills each row moves.** When pricing or model availability changes, you re-point the tiers, not rewrite the loop.

## Changelog

- **v1.1 (2026-07-20)** — Published in the claude-ops repo as the `routing/` kit. Added the routing-cards pattern and the research-fleet cost rule (both from the personal manual); cross-references repointed to repo paths.
- **v1.0 (2026-07-20)** — Team-transfer version. De-personalized from Ben's original Fable Orchestration Scaffolding (shipped 2026-07-03, smoke-tested that day; validated in practice since). Frontier tier generalized from "Fable" to "your top available model"; routing-card examples specific to Ben's brand pipeline removed; distribution moved to a shareable git repo. Original personal manual retains the Fable-specific economics and B4/newsletter routing cards.
