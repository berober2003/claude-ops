# Delegation Contract

The standard brief for handing a big build to an autonomous session. Fill
every field — thin fields produce drifting runs. Goal-level by design:
outcomes and constraints, never step lists. The session you hand this to
writes its own plan (literal enough for cheaper models to execute — the
bridge rule in `docs/model-routing.md`).

---

## 1. Outcome

What exists when this is done, stated as a destination. Not steps, not
activities — the artifact, system, or state.

**Required: a done-condition command.** Name one machine-checkable command
that proves the outcome — a repo-versioned script or a standard target
(pytest, npm test, make <target>) inside the work's own repo, never inline
shell written in this document. The review gate runs exactly this command
before it may return SHIP; a contract without one is defective and the gate
will flag it. Exit 0 is necessary for SHIP, never sufficient — outcomes a
script can't capture still get stated here in prose.

> Example: "The quarterly review is published: movement analysis, re-scored
> deltas, and the newsletter issue drafted. Done-condition command:
> `scripts/verify-quarterly-review.sh` exits 0."

## 2. Why it matters

The decision or value this enables. The model routes effort better when it
knows what the output feeds.

## 3. Boundaries and non-goals

What is explicitly out of scope. Name the tempting adjacent work you do NOT
want.

> Example: "No re-scoring runs (that's the expensive API job — flag instead).
> No site deploys."

## 4. Act without asking

What the run may do freely — the reversible actions that follow from the
outcome.

> Example: "Create/edit project files, run read-only queries anywhere, save
> drafts, spawn subagents."

## 5. Pause and ask

The genuine stop-and-ask triggers: destructive or irreversible actions, real
scope changes, spends above the budget cap, anything outward-facing (publish,
send, post).

## 6. Hard stops

All three, always:
- **Budget cap:** max spend or token target (e.g., "$20 API" or "300k output tokens")
- **Time cap:** wall-clock limit (e.g., "2 hours, then report where you are")
- **Done condition:** the objective test that ends the run, anchored on the
  §1 done-condition command exiting 0

## 7. Verification cadence

How the run checks itself: fresh-context verifier subagents at meaningful
intervals (per unit, per phase — not per step), verifying against this
contract and the plan. Progress claims must trace to tool evidence, never to
intention. The final check is the review gate (`agents/review-gate.md`),
which runs the §1 done-condition command itself and cannot return SHIP unless
it exits 0 — keep that command green as you go, don't leave it for the end.

## 8. Memory capture

What the run should persist for future sessions: lessons to the memory
system, activity to the project tracker, research artifacts saved where the
next session finds them (research is a durable asset).

## 9. Final summary spec

Reader-ready, written for someone who didn't watch the run: outcome first,
plain sentences, no working shorthand, files as clickable paths, what was
verified vs. skipped, open items last.

## 10. Refusal hygiene

Never ask any model to dump its internal reasoning — request structured
rationale in the answer instead. If a session gets classifier-flagged
mid-run, restart clean rather than fighting it mid-context.
