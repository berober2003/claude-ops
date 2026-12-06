# Model Routing — Setup

A small set of files that make Claude Code use the *right* model for each job: the smart, expensive model writes the plan and delivers the final verdict; cheaper, faster models do the execution in the middle. It cuts cost and — more importantly — makes big builds more reliable, because a fresh-context reviewer checks every "done" claim against the actual artifacts before anything ships.

Five minutes to install. Nothing to run, no dependencies — it's Markdown config that Claude Code reads automatically.

## The idea in one loop

```
Frontier model  → writes a literal plan
Cheaper model   → executes the plan
Fresh frontier  → reviews the result → SHIP or FIX-LIST
```

You put the expensive model only where thinking compounds (the plan, the verdict) and keep it out of the middle where a good spec is enough.

## What's in this folder

| File | What it is |
|---|---|
| `routing/POLICY.md` | The always-loaded routing policy. Copy into your `~/.claude/CLAUDE.md`. |
| `templates/delegation-contract.md` | The 10-field brief for handing off a big build. |
| `templates/review-gate.md` | The authoritative review-gate prompt. |
| `agents/review-gate.md` | The installable reviewer agent (fresh context, frontier tier). |
| `routing/OPERATING-STRATEGY.md` | The full manual: when to use which session, subagent tiering, the gate walkthrough, effort levels. |

## Install (per person, once)

1. **Add the routing policy.** Open your `~/.claude/CLAUDE.md` (create it if it doesn't exist) and paste the contents of `routing/POLICY.md` under a heading like `## Model & Effort Routing`. This is what makes every session route by default.

2. **Install the review-gate agent.** Copy `agents/review-gate.md` into `~/.claude/agents/`:
   ```
   cp "agents/review-gate.md" ~/.claude/agents/
   ```
   Then open it and set the `model:` line in the frontmatter to your top available tier (`opus` if you don't have Fable). It registers automatically — no restart needed.

3. **Keep the templates handy.** Copy the `templates/` folder somewhere you'll find it (e.g. `~/.claude/templates/`), or just open them from this repo when you need them. They're reference docs you paste from, not auto-loaded.

4. **Read `routing/OPERATING-STRATEGY.md` once.** It's short and it's the part that actually changes how you work.

> Project-level alternative: instead of your personal `~/.claude/`, you can drop `agents/review-gate.md` and the policy into a project's `.claude/` directory. Then anyone who opens that repo inherits the loop automatically — good for shared codebases.

## How to actually use it

**Small, familiar task?** Just work — you're already in the right (cheaper) tier. Nothing changes.

**Big or fuzzy build?**
1. In a frontier session, fill out `delegation-contract.md` (or just describe the outcome and let the session draft the contract with you).
2. Launch it as a `/goal` (frame at the bottom of the contract template). The session writes a literal plan, then executes — dispatching mechanical parts to cheaper subagents.
3. When it's done, run the gate:
   > "Run the review gate on [the work] against [the plan/contract]."
4. Fix-list → fix → re-run the gate. SHIP → you're done, with evidence.

**Rule of thumb for which session to open:** if your first message is a question or "figure out…", open your frontier model. If it points at a plan or a known shape, use a cheaper tier.

## Notes

- "Frontier" = your best available model. Fable if you have it, otherwise Opus. The roles matter; which model fills them is yours to set.
- Never tell a model to "show your thinking" — it can trip a refusal classifier on some models. Ask for structured rationale in the answer instead.
- Questions → [open an issue](https://github.com/berober2003/claude-ops/issues).
