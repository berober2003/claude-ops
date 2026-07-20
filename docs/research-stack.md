# The Research Stack — Layer the Sources

Don't default straight to web search. Every research question gets layered
through sources in order of what each is uniquely good at. The value is
combinatorial: an expert's framing + your own prior thinking + the live web,
stacked, beats any single source. One source is fine when the question is
narrow; stack them when it's meaty.

## The layers, in order

1. **Curated expert library first, when the topic is in its domain.** I keep a
   read-only MCP connection to a trusted expert's full content library
   (posts, guides, prompt kits). For topics inside that expert's wheelhouse,
   start there and pull the framing before touching the broader web. And skip
   it entirely outside its domain — one expert's library adds noise, not
   signal, on topics they don't cover. Knowing when *not* to use a source is
   half the layering.

2. **Your own knowledge base second.** If the topic touches something you've
   already thought about (notes, captured voice memos, prior research), pull
   it so new research builds on existing context instead of starting from
   zero. For me that's a notes MCP with ~1,400 notes; the point is the layer,
   not the vendor.

3. **Perplexity for market context and current facts.** The workhorse for
   anything broad, current, or vendor-specific — grounded answers with
   citations. Use the deep-research mode for multi-source investigations,
   not for quick lookups.

4. **Firecrawl when you need the actual page.** Search summaries flatten
   things. When the detail matters — pricing tables, docs, a specific claim —
   scrape and extract the real source. Also the fallback when a topic is too
   fresh or too niche for the search layer.

5. **Built-in web search as the last resort,** when the above are unavailable.

## Rules that make it work

- **Research agents run on cheap models.** Fan-out gathering goes to
  Sonnet-or-below subagents; the frontier model gets the synthesis and the
  "so what." (Learned by burning a spend limit with a frontier research
  fleet. Once.)

- **Source-grounded claims, always.** Anything public-facing that references
  a real-world fact — a funding round, a launch, a number, a quote — carries
  a link to a real source, verified before it's written. Temporal claims
  ("this week," "just announced") are the highest-risk class: verify the
  timing, not just the fact. If it can't be sourced, cut it or soften it to
  what's true.

- **Research is a durable asset.** Briefs get saved where future sessions
  find them. A rerun should diff against prior research, not redo it.

- **The contrarian view gets a seat.** A brief that feeds a real decision
  includes the strongest case against its own conclusion.
