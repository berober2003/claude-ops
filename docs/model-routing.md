# Model & Effort Routing

Route by task shape, not habit. The frontier tier is expensive and smart; the
mid tier (Sonnet/Opus) is cheap and reliable with a good spec; the small tier
(Haiku) is nearly free and fine for mechanical work. The whole policy is about
putting the expensive model at the two points where intelligence compounds —
the plan and the verdict — and keeping it out of the middle, where a spec is
all that's needed.

## The routing table

| Task class | Tier | Effort default |
|---|---|---|
| Strategy, planning, ambiguity resolution, synthesis, final review | Frontier | high |
| Execution from a written plan; research needing factual accuracy | Sonnet / Opus | medium |
| Mechanical: sorting, extraction, classification, formatting, parallel checks | Haiku | low–medium |

## Which session do I open?

The test is **job legibility**, not model loyalty (credit to Nate B. Jones for
this framing — it held up under our own testing):

**Open a frontier session when the shape of the work is unknown.** You can't
describe what good looks like yet, the answer crosses domains, review would be
hard, or being directionally wrong costs hours. Strategy, architecture,
ambiguous multi-threaded requests, anything where the first job is figuring
out what the artifact even is. Also: final review of big work.

**Open a mid-tier session when the artifact is familiar.** You know what good
looks like and can check it fast. Executing an existing plan, routine content
from a template, data cleanup, standard code changes. This is most of the
workday, and it's why you rarely run out of tokens.

Rule of thumb: if your first message would be a question or a "figure out…",
it's a frontier session. If it's an instruction pointing at a plan or a known
shape, it's an execution session.

One standing frontier trigger: the weekly planning conversation. Bring the
messy pile ("here's what's going on, what should we do"), leave with
delegation contracts and plans that cheaper sessions execute all week.

## The bridge rule

Frontier sessions write plans literal enough for cheaper models to execute
without inferring intent: numbered steps, exact file paths and commands, named
error behaviors, per-unit verification. If a plan can't be executed without
the conversation that produced it, the plan wasn't literal enough — that's a
plan defect, send it back.

Skills stay single-version and model-agnostic: a skill is a spec, useful to
every tier. The model-varying layer is the routing table and the briefing
style — goal-level briefs for the frontier tier, literal steps for the
execution tier.

## Subagent tiering inside one session

You don't switch sessions to route — any session can spawn subagents on
cheaper (or more expensive) models:

- **Model override on a subagent.** The Agent tool takes a model parameter.
  Say it in plain English: "dispatch that to a Haiku subagent."
- **Custom agents.** Files in `~/.claude/agents/` become named agent types
  with their own model pin (see `agents/review-gate.md` in this repo).
- **Workflows** (multi-agent orchestration with loops and fan-out) sit behind
  an explicit opt-in for when you want dozens of agents on something.

A frontier session that plans can dispatch the cheap execution itself — the
routing policy tells it to.

One hard-won constraint: **research agent fleets run on Sonnet or below,
never the frontier tier.** A fan-out of frontier subagents burns a spend limit
shockingly fast, and gathering doesn't need the expensive model — synthesis
does.

## Effort levels

| Effort | Use for | Skip when |
|---|---|---|
| low | Formatting, classification, quick rewrites | Anything with hidden dependencies |
| medium | Interactive routine work — the sleeper: near-high quality, cheaper and faster | The output drives a major decision |
| high | Serious supervised work — default for real builds and reviews | You just need a quick answer |
| xhigh | Decision-critical passes: final review before an expensive commitment | Routine work, tight budget |
| max | Rarely, supervised only — unstable runtime and output variance | Ever unattended |

## Routing cards

For recurring artifacts (a weekly content run, a newsletter issue, a research
brief), write a five-field routing card once instead of re-deciding every
time: **source material, output shape, route, review checklist, escalation.**
The escalation line is the one that earns the card — it names the moment the
cheap route stops being cheap ("new content *strategy* → frontier session
first; the skill executes what strategy decided").

## Refusal hygiene

Never ask a model to dump its internal reasoning ("show your thinking") —
on frontier models this can trip a reasoning-extraction classifier. Ask for
structured rationale in the final answer instead. If a session gets flagged
mid-run, restart clean rather than fighting it mid-context.
