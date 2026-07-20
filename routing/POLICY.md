# Model & Effort Routing — Team Policy

Route by task shape, not habit. The point of this policy is simple: put the smartest (most expensive) model only where intelligence compounds — writing the plan and delivering the final verdict — and let cheaper, reliable models do the middle when a good spec is all they need.

Copy this section into the `## Model & Effort Routing` block of your own `~/.claude/CLAUDE.md` (or a project `.claude/CLAUDE.md`). It's meant to be always-loaded and short.

## The tier table

| Task class | Tier | Effort default |
|---|---|---|
| Strategy, planning, ambiguity resolution, synthesis, final review | **Frontier** (your top available model) | high |
| Execution from a written plan; research needing factual accuracy | **Mid** (Sonnet / Opus) | medium |
| Mechanical: sorting, extraction, classification, formatting, parallel checks | **Cheap** (Haiku) | low–medium |

"Frontier" means whatever your best available model is. If you have Fable, that's it; if not, Opus is your frontier tier. The **roles** in this table survive model and price changes — only which model fills each row moves.

## Effort rules

- `medium` — interactive routine work. The sleeper setting: near-high quality, cheaper and faster.
- `high` — serious supervised work; the default for real builds and reviews.
- `xhigh` — decision-critical passes (final review before something expensive to reverse).
- `max` — rarely, supervised only; unstable runtime and output variance.

## The two hard rules

1. **The bridge rule.** A frontier session writes plans literal enough that a cheaper/older model can execute them without inferring intent — exact file paths, named error behavior, per-unit verification. Frontier model plans; any model executes.
2. **The gate rule.** Closing execution-tier work runs the review gate (`agents/review-gate.md`): a fresh-context frontier review against the plan and spec, **never performed by the session that built the work.**

## Classifier hygiene

Never instruct a model to dump its internal reasoning ("show your thinking") — on some frontier models this can trip a reasoning-extraction refusal classifier. Ask for structured rationale in the final answer instead. If a frontier session gets flagged mid-run, restart clean or continue on the fallback model rather than fighting it mid-context. Route security-flavored subtasks to a fallback model by default.

## Subagent tiering (inside one session)

You don't switch sessions to change models — any session routes per task:

- **Model override on a subagent.** The Agent tool takes a `model` parameter (`haiku`, `sonnet`, `opus`, or your frontier model). Say it plainly: "dispatch that to a Haiku subagent."
- **Custom agents.** Files in `~/.claude/agents/` become named agent types with their own model pin (that's how `review-gate` works). They register mid-session, no restart.
- **Workflows.** Multi-agent orchestration (loops, fan-out) behind an explicit opt-in — say "use a workflow." Per-agent model/effort overrides apply there too.

A frontier session that plans can also *dispatch* the cheap execution without you opening a second session — the routing policy tells it to.
