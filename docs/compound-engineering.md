# Compound Engineering — Always On

Compound engineering is the practice of making every unit of work improve the
system that does the work: lessons get documented where the next session reads
them, plans encode what previous plans got wrong, and the harness compounds
instead of resetting to zero each conversation. I run it via Every's
[compound-engineering plugin](https://github.com/EveryInc/compound-engineering)
(Kieran Klaassen's work — go star it), wired in as a standing directive
rather than something I remember to invoke.

## The always-on spine

Every non-trivial dev task runs this loop:

1. **Brainstorm** — before building anything non-trivial, explore the idea
   into a right-sized requirements doc.
2. **Plan** — a structured implementation plan before any code. Written to the
   bridge rule: literal enough for a cheaper model to execute (see
   `../routing/POLICY.md`).
3. **Work** — execute the plan with quality checks.
4. **Review** — completed work reviewed against the plan, not against vibes.
5. **Compound** — the step most people skip and the one that names the whole
   practice: document what was learned in `docs/solutions/`, update the
   project's shared vocabulary, so the lesson feeds every future session.

Skip brainstorm/plan only for truly trivial fixes. When in doubt, plan.
The ratio to internalize: **80% planning and review, 20% execution.** Typing
was never the bottleneck; being directionally wrong was.

## Trigger-based, not schedule-based

The spine is always on. The rest of the plugin's ~37 skills fire on
condition, not cadence: a debug skill that runs *before* proposing any fix, a
simplify pass after implementation, commit/PR skills that write
value-communicating messages, a promote skill that drafts announcement copy
after shipping. I keep a hand-maintained trigger map (one line per skill:
"fires when…") so the right skill fires the moment its condition is met,
without running all of them every time.

## Current docs before integration code

One cross-cutting rule inside Plan and Work: any build touching an external
API, SDK, or library fetches current documentation *before* API shapes get
written down — I use [Context Hub](https://github.com/andrewyng/context-hub)
(`chub search` in Plan, `chub get` in Work), falling back to official docs via
the research stack on a registry miss. Training-data memories of an API are
guesses; the plan should encode verified endpoints. Discovered gotchas get
annotated back into the registry, which is compounding applied to
documentation.

## How this becomes "always on"

The directive lives in the global `~/.claude/CLAUDE.md`, which every session
loads: "use compound engineering workflows for ALL development work — this is
not optional and should not require remembering to invoke it." A SessionStart
hook auto-updates the plugin weekly. The trigger map is a file the session
reads at the start of dev work.

That's the general pattern for any behavior you want permanently: encode it
in the config the harness loads, don't rely on remembering to ask. Memory
that lives in prompts evaporates; memory that lives in the harness compounds.
