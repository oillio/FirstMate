Superseded in part by ADR-0012 (no book stores). The L, M, and R tier ideas stay candidates in docs/process/development-process.md.

Sailing Wiki — Boundaries & App Interaction (v0.2)

Project: Lagoon 46 Digital Crew Member ("First Mate")
Status: Draft for review. Not adopted.
v0.2 change: adds §6.1, the curation process — human-authored, with the Librarian role (defined in dev-team-structure.md §2.5) as the single agent write path.
Companion doc: dev-wiki-design.md (the separate developer-side store).

1. What the sailing wiki is

A "second brain" of general seamanship and boating knowledge — the soft, human-curated, paraphrased-and-authored advice layer. It is the place for judgment, rules of thumb, and how-to-think-about-it knowledge.

It is explicitly not a system of record for facts that a decision depends on (depths, tides, forecasts, vessel limits). Those come from authoritative structured sources. The wiki advises reasoning; it never supplies ground truth.

2. The boundary that actually matters

The intuitive split — "safety-critical components vs. everything else" — is the wrong line and hides a category error. The real test is:

What is the consequence of a human or agent acting on this output?

A book-fed advice layer is acceptable as an input only where being wrong is cheap, reversible, and the human is plainly in the loop. Where a wrong-but- confident output can ground the boat, cause a collision, or get rubber-stamped by a tired skipper at 0200, the wiki is walled off — regardless of whether the software is labelled "advisory."

This reframing matters because "advisory" protects the software's liability, not the skipper's safety. A passage plan is "only advice" and is also one of the most dangerous outputs the whole system can produce, precisely because it looks authoritative.

3. Access tiers

Each subsystem is assigned a tier. The tier defines whether and how it may touch the sailing wiki.

Tier L — Low consequence: wiki permitted as a runtime advice source

Subsystems: sail-trim advisor, maintenance / inspection tracker.

Being wrong is cheap and self-correcting: bad trim advice costs half a knot or a flogged sail; bad maintenance advice is caught at the next inspection. The human is unmistakably in the loop and the stakes are low.

May query the wiki at runtime for suggestions.
Must return provenance with any suggestion (which source it came from), so conflicting advice between sources is visible to the user.
Output is framed as suggestion, never instruction.
Tier M — Intermediate: wiki advises the human's reasoning, never the plan's facts

Subsystem: route / passage planner.

The software is advisory but the domain is high-consequence (grounding and weather are what kill cruisers). This tier exists specifically so the planner is not mislabelled as low-stakes.

The wiki may supply general seamanship judgment to the human: how to think about a lee shore, when a tidal gate matters, heavy-weather rules of thumb.
The wiki may not supply any fact the plan rests on. Charted depths, tidal data, live forecast, and vessel performance limits come only from authoritative structured sources.
The wiki may not compute or assert that a route is safe. It informs how the skipper reasons; it does not produce or bless the plan.
Every plan-critical fact carries its authoritative source. No paraphrased-book RAG anywhere in the plan's factual basis.
Tier R — Regulated: architecturally denied access to the wiki

Subsystems: hazard lookout, anchor watch, and any future engine-control / docking assistant.

These need repeatable, well-understood, testable behavior measured against frozen eval floors. A self-mutating, paraphrased, plausible-but-unverified knowledge source is the exact opposite, and is the Silent Drift failure mode in disguise.

No read access to the wiki. Enforced by permission (keys), not by instruction (prompts). The agent must be unable to query the store, not merely told not to. Same physical store, denied at the credential boundary.
All decision inputs come from the agent's Agent Specification, its frozen eval suite, and authoritative live data (camera, radar, AIS, sonar, GPS, charts).
The future docking assistant sits at the top of this tier and additionally requires the engine-control safety bar (active control, rollback, hard gates) — out of scope for this doc but noted so the boundary isn't mistaken for the whole safety story.
4. Access matrix
Subsystem	Tier	Wiki access
Sail-trim advisor	L	Read, with provenance
Maintenance / inspection tracker	L	Read, with provenance
Route / passage planner	M	Read judgment only; no plan-critical facts
Hazard lookout	R	None (denied by key)
Anchor watch	R	None (denied by key)
Docking assistant (future)	R	None (denied by key)
5. How the First Mate app interacts with the wiki

Stack-dependent. Mechanism below is described in terms the eventual stack must satisfy, not a chosen implementation. No framework is assumed.

The wiki is read-only to all agents. No agent writes to it at runtime. Curation (adding/editing knowledge) is a human, off-watch activity.
Access is mediated, not direct. Tier-L and Tier-M agents reach the wiki through a single retrieval interface that (a) enforces the tier rules and (b) attaches provenance to every result. Tier-R agents hold no credential for that interface at all.
Provenance is mandatory in the soft layer. Every returned suggestion carries its source so the user can weigh conflicting advice. This is lighter than the regulated subsystems' eval floors, but it is not zero.
Plan-critical facts bypass the wiki entirely. The planner's depths, tides, and forecast are fetched from authoritative structured sources on a separate path the wiki cannot intercept or supply.
Separation is architectural. The containment is the credential boundary. A prompt rule saying "don't use the wiki for navigation facts" is documentation, not a control.
6. What may go into the wiki (content boundary)

Knowledge sources must be appropriately licensed. Acceptable:

Public-domain seamanship texts.
Official / regulatory sources (e.g. COLREGs/IRPCS, NOAA and Admiralty publications, RYA/USCG materials).
Manufacturer manuals for your own equipment.
Knowledge you author or paraphrase yourself from your reading and experience.

Not acceptable: wholesale ingestion of in-copyright sailing books into the store. "It's open-source" and "it's just for me" do not change that. Where a great book shapes your understanding, the wiki holds your restated knowledge, not the book's text.

6.1 Who curates, and how (the Librarian)

The wiki is the skipper's seamanship, externalized. Curation is human-led by design — not only for the content-boundary reasons above, but because authoring the entries is itself the exercise that keeps the skipper's domain judgment sharp. Delegating the authoring would recreate the book-fed RAG this document exists to prevent, one paraphrase at a time, and would feed the deskilling risk the dev-team doc guards against.

One agent role assists: the Librarian (dev-team-structure.md §2.5), a clerk, not an author. It formats, links, and provenance-tags entries the human writes or dictates; validates citations against the source list in §6; flags contradictions between entries for human resolution; and may draft entries from official sources only (restating a COLREGs rule, tabulating a manual's service intervals) for human ratification. It never synthesizes judgment, never resolves contradictions itself, and never reorganizes the store unsupervised.

Write access follows keys-not-prompts:

Librarian identity: the only agent credential that can propose branches.
Human: the only merge authority. Merged entries constitute the wiki's ratified lane — which is precisely what qualifies them as legitimate ground truth for Tier-L/M runtime queries.
Domain Reviewer identity: read-only. It reviews specs against the wiki; if it also wrote the wiki, its provenance chain would be circular.
Runtime and pipeline identities: per the access matrix in §4; no write path exists for any of them.

The Librarian is activated when the wiki is first built (roadmap Phase 3–4, alongside its first consumer, the maintenance tracker) — not before.

7. Open questions (not yet decided)
Retrieval mechanism and where the wiki physically lives — stack-dependent, open.
Whether Tier-M's "judgment vs. facts" split needs a hard schema or is enforced by the retrieval interface's source typing.
How provenance is represented and surfaced to the user in each Tier-L agent.
Whether the maintenance tracker is purely Tier-L or has any Tier-M edges (e.g. advice that affects seaworthiness).

These resolve into ADRs in the dev wiki as they're decided.