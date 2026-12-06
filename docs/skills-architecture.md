# Skills Architecture — a Library, Not a Pile

Skills are packaged procedures the model loads on demand: a markdown spec
with a trigger-worded description, living in `~/.claude/skills/<name>/SKILL.md`.
Mine number about 25 local skills plus plugin sets. What makes them a system
rather than a pile is a few design rules.

## Design rules

**A skill is a spec, and specs are model-agnostic.** One version of every
skill, usable by every model tier. The frontier model reads it as context; the
execution model follows it as procedure. If a skill only works on the
expensive model, it's underspecified — fix the skill, don't fork it.

**The description is the trigger, so write it like one.** The model decides
whether to load a skill from its description alone. Descriptions front-load
trigger phrases ("use when the user says X, Y, Z"), name what the skill does
NOT cover, and point misses at the right neighbor ("NOT for product
photography — use that other skill"). A skill that never fires usually has a
description problem, a skill problem second. Cover the misspellings your
own hands actually type.

**Skills own pipelines end-to-end, with human gates built in.** The best
skills run a whole workflow — pull live data, draft, render assets, run a
review pass, stage the output — and encode where they must stop. My content
skills stage drafts and never publish; the publish flag flips only on an
explicit human signal, and that gate lives in the skill text itself. An
automation that knows where it must stop is one you can trust with the rest.

**Standing directives beat per-request invocation.** Skills that should apply
to everything (a writing-voice pass, a design pipeline for any UI work) get a
standing directive in the global CLAUDE.md — "this applies to ALL writing
output, not per-request" — so quality floors don't depend on remembering to
ask.

## The library by shape

What ~25 skills look like when they're a system — mine group into six shapes:

- **Content pipelines** — flagship blog posts, weekly branded social content,
  newsletter issues. Backlog → draft in my voice → assets → staged for my
  punch-up. The human gate is non-negotiable.
- **Creative generation** — image generation (with per-model routing and the
  hard rule that any in-image text is spelled verbatim in the prompt or
  composited in code), video rendering, print collateral.
- **Voice and quality** — a voice skill and lint that catch AI writing tells, grounded
  in a corpus of my actual writing from years before LLMs existed. The
  anti-model matters as much as the model: AI-imitations of your voice are
  worse anchors than nothing.
- **Research & analysis** — the layered research stack (see
  `research-stack.md`), current-API-docs fetching, domain analytics.
- **Ops & life admin** — receipt extraction and filing, document sorting,
  travel planning, email triage planning (plan-only: the model plans, a
  deterministic executor applies — see the job contract, rule 9).
- **Publishing** — pushing artifacts to my own domains with the git workflow
  encoded, so "put this on my site" is one sentence.

## Maintenance

Skills compound only if they're maintained: after any correction, the lesson
gets encoded back into the skill (or the global config) the same session —
not just acknowledged. A skill that gave you a wrong result and didn't change
afterward is a bug you chose to keep.
