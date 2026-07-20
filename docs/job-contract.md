# The Job Contract

Rules for running a fleet of unattended automation jobs (launchd, cron, headless
`claude -p`) without them silently rotting. Every one of these came from a real
failure. A new job conforms to this contract or it doesn't ship.

## The contract

1. **Local-canonical.** Code and working files live on local disk (`~/…`),
   never inside a cloud-sync folder. OneDrive and Google Drive evict idle files
   to dataless placeholders; a background job that execs or truncate-opens one
   deadlocks (`EDEADLK`, exit 126). Cloud folders get best-effort *mirrors* or
   symlinks for browsing, and a mirror failure never fails the run.

2. **One wrapper for every job.** A single run wrapper provides, per job:
   - **Hard timeout** — macOS has no `timeout(1)`; use a perl alarm
     (`perl -e 'alarm shift @ARGV; exec @ARGV' 3600 <cmd>`). Daemons opt out
     explicitly.
   - **Lockfile** — one instance per job key. `mkdir` is the atomic primitive;
     break stale locks only when the holder PID is dead. A clean overlap skip
     exits with a distinct code and is never recorded as a failure.
   - **Output capture** — tee'd to a per-job log, rotated at a size bound.
   - **Guaranteed terminal status** — a `running` record at start and a terminal
     record on EVERY exit path (success, failure, timeout, SIGTERM) via traps.
     A job that dies without reporting is worse than a job that fails loudly.

3. **Success means delivery, not exit 0.** A job that produces an artifact
   verifies the artifact landed before recording success — the file exists, the
   row is fresh, the heartbeat advanced. A model CLI exiting 0 is never, by
   itself, success.

4. **Bounded I/O everywhere.** Every network call, subprocess, and mail
   operation carries a timeout. Transient reads retry with backoff; writes retry
   only on connection errors, because a 5xx response to a write may have landed
   and retrying can double-insert.

5. **Daemons are probed, not trusted.** A keep-alive daemon must not leave an
   eternal `running` record — that's a lie. A separate discovery pass probes the
   real PID and writes one truthful liveness record. Orphaned `running` records
   older than a day are swept to failure.

6. **Declared cadence.** The plist or cron schedule is the declaration; derive
   the expected interval from it and judge staleness against it. A job with no
   derivable cadence shows as no-data — fix the declaration, don't ignore the
   tile.

7. **A board is the failure surface; email is opt-in.** Every run's true outcome
   lands on an always-on status board. Email alerts fire only on state
   transitions (green → failing) plus one daily digest, and only when explicitly
   enabled. Also: **quota is not failure.** A model job that hits a usage cap
   should record a distinct `deferred` status — amber on the board, excluded
   from uptime math, no alert — because it backed off and will clear at the
   reset, which is a different thing from a crash.

8. **Offsite the code.** Every script a job runs lives in a git repo with a
   remote. Snapshot the plists into the repo too, so a fresh machine can rebuild
   the whole fleet by copying them back and bootstrapping each.

9. **Injection containment for model jobs.** Any headless model invocation that
   ingests third-party content (email, reviews, web pages) runs contained: no
   permission bypass, an explicit tool allowlist, a turn cap, a secret-free
   environment, and deterministic pre/post steps that own all privileged I/O.
   The model plans; a dumb executor applies the plan.

## When adding a new job

1. Script lives in a repo with a remote.
2. The schedule routes through the wrapper (or documents why it can't, and
   implements the same guarantees itself).
3. Declare the cadence honestly.
4. If it runs a model on untrusted content, contain it (rule 9).
5. Kick it once manually and watch the run land green on the board before
   walking away.
