---
name: gem-authoring
description: Use when writing, reviewing or editing a gem, tenet, rule or foundation principle in this repo (anything under gems/), or when asked what makes a good or bad gem. Covers the layers and voices, the search-first workflow, the quality rubric and lint, and how the rubric improves from reviewer verdicts.
---

# Authoring gems in mindpalace

## Layers and voices (read AGENTS.md for the full rules)

- **Foundation** (`gems/foundation/`): the owner's own principles. Voice: my own. Propose additions as drafts and ask; never add silently.
- **Tenets** (`gems/<school>/tenets/`): a school's meta principles in my reading. `grounding: derived` (cites a foundation principle in `because`, and the notes say why) or `native` (cites none, and the notes say why not).
- **Rules** (`gems/<school>/rules/`): the author's own principle: a paraphrase, a quote of 25 words or fewer, a page or pointer. Voice: author's words.
- Dependencies point down: rules rest on tenets, tenets on the foundation. A school relies only on itself and the foundation.
- Three voices, never mixed: author's words (a checked quote), my reading (tenets, plain lines, why two passages clash), my own (foundation, audit findings, suggestions).
- Tenets and foundation principles lead with a crisp `name:` (3 words or fewer) and a `plain:` one-liner a non-expert can repeat.
- Never mark a gem `accepted`: it needs a credence, a `reopen_if`, and a check by someone other than the drafter (`claude`). Label every judgment you make as a draft.

## Workflow

1. **Search first.** `python3 tools/search.py "words" --school ID` answers "do we already have this?" Do not write a near-duplicate.
2. **Never type a quote.** `python3 tools/search.py --quote "loose paraphrase" --school ID` returns verbatim spans of 25 words or fewer; write the rule with `tools/addrule.py`. A quote the index returned is verbatim by construction.
3. **Write the claim in your own words**, one claim per gem, with a condition (`applies_when`) and an action (`prescribes`).
4. **Check it.** `python3 tools/gemlint.py --gem ID` for the mechanical rubric, then `sh tools/verify.sh` (structure, every quote, all tests). Do not commit until both are clean.
5. **Judgments are drafts.** Which tenet a rule follows from, whether a quote really supports the claim, whether two gems clash: say it is a judgment, label it a draft, and ask the owner to review. Do not spend model effort on what a script can decide.

## Two quote traps, from the Stoic and Naval audits

- **A quote that cannot stand alone.** A quote that opens with a pronoun or connective ("But that only works...", "They're just reading you...", "To summarize the fourth type:") may leave its referent outside the 25 words, so the rule says more or less than the author did. Check each such quote in its paragraph and requote from the sentence that names the subject. Do not lint this: self-contained sentences like "It is far better to weight the opinions of more capable decision makers" start with "It" and are fine.
- **The wrong speaker.** In an interview or edited conversation a quote can be the interviewer's summary and not the author's words (Nivi's "stirring the pot" line filed as Naval's). For transcripts, find the nearest preceding speaker label before accepting a quote, and mark conversation transcripts `source_kind: transcript`, never primary.

## Writing a clash (`opposes:`)

A clash passing `gems.py check` only means the structure is valid: two gems sit on opposite poles of an axis. It says nothing about whether they actually contradict. Before asserting one, run this test on the surrounding source text, not only the 25-word quotes:

0. **Are the two `applies_when` guards disjoint?** If the conditions never hold at once (peacetime vs wartime, a general rule and its named exception, a rule and the decision type it depends on), these are branches of one conditional thesis, not a clash or a tension. The condition is the routing rule. Stop here. Record the branches with `routes:` and let each gem's `applies_when` carry the criterion.
1. **Same subject?** Name each side's referent in a few words. If they differ (the market vs the data you have, a goal vs a method, a thing vs a proxy for it), it is probably not a clash.
2. **Same conditions?** Could both rules be live in one situation?
3. **Can one actor follow both at once?** If yes, it is not a clash. Usual non-clashes: goal vs method, a rule and its own bound, strategy vs execution, two failure modes of one aim, different time horizons.
4. **Does the author already reconcile them?** Then it is a routed tension, not a contradiction.
5. **Steelman "they agree"** as hard as "they clash", then pick. Write the reason as a test result (how they cannot both hold), never as a restatement of the two quotes.

Patterns that showed up when 17 of the first 19 authored clashes failed this test (one independent reader; see `audits/clash-reaudit/REPORT.md`):

- **Different verbs:** one gem governs what you may say or ask, the other what you do or accept.
- **Label vs trait:** "not believable", "inexperienced" and "failed repeatedly" are different predicates.
- **Filter vs frequency:** a rule about when to act does not assume how often the chance appears.
- **Scope slip:** compare the gem's `prescribes` with its quote; a stretched paraphrase can manufacture a clash.
- **The author's own aim or bound:** read the paragraph around the quote for "aimed at", "unless", or a definition of when each applies.
- **A shared concrete case:** write one situation where both `applies_when` clauses hold and a single actor cannot do both.

A trade-off that needs weighing is a *tension*, not a *clash*. Do not label it a clash.

Every `opposes:` or `weighs:` reason must start with `Case:` and name one concrete situation where both passages apply at once. `gems.py check` enforces the form only; the case is what the independent reader tests. If you cannot write it honestly, there is no pair. Do not keep a pair because the schema or the explorer has room for one.

Second worked failure: Horowitz's peacetime mode (delegate broadly, when the company has a large lead and a growing market) and wartime mode (decide fast, when it faces an existential threat) were filed as a tension to weigh. Their conditions are disjoint, so they are two branches of one thesis; nothing is weighed, and the routing rule is the phase. It survived two reviews because the first reader scored it 0.65 and I kept the borderline pair, unmarked, instead of testing it myself. Under the doubt rule it could have stayed only as a visibly flagged item.

Worked failure: Andreessen, "the only thing that matters is getting to product/market fit" vs Horowitz, "left to themselves, [product teams] will optimize the product around the data they have". It was asserted as follow-vs-lead. It is not a clash: Andreessen names the goal (the market's real pull); Horowitz warns that existing usage data is a narrow proxy for that market and tells the CEO to reach past it toward unmet demand. Same direction; the axis question had conflated "the market" with "the data". An independent reader, who had not written the reason, caught it in a minute. So: have a fresh reader apply this test to every clash you author, and treat the axis wording as suspect too.

## The rubric

Epistemology is the boundary on this rubric. Every criterion has a `rests_on` list naming the foundation principle that justifies it (for example Test by refutation justifies the falsifier rule, Pragmatic meaning justifies condition-and-action and plain wording). If a criterion seems wrong, argue from its principle or from reviewer evidence, never from taste, and propose the change as a draft. The mapping is the owner's to review.

`tools/rubric.json` is the checklist: each criterion has a one-sentence why and a good and a bad example (real gems where possible). Read it rather than relying on this summary. Criteria marked `mechanical` are run by `gemlint.py`; those marked `judgment` need a reader, so check them yourself against the source before you finish.

Three pairs to calibrate by:

| Criterion | Good | Bad |
|---|---|---|
| Crisp name | `Margin of safety` | `Buy only when the price leaves room for being wrong` (that is the statement, not a name) |
| Paraphrase, not copy | title "Avoid leverage that can wipe you out, because one zero erases all prior gains" over the quote "History tells us that leverage all too often produces zeroes..." | title identical to the quote, so the author's words pass as mine |
| Plain one-liner | "Never bet more than you can afford to lose, however good the odds look." | "Operationalize epistemic humility through sequential posterior updating." |

## How this improves

The rubric is meant to get better from evidence, not from taste.

1. A reviewer's verdicts in the explorer (checked, or sent back with a reason) are appended to `audits/reviews/log.jsonl`, with the lint flags the gem had at the time.
2. `python3 tools/rubric.py report` tests whether each mechanical lint rule actually predicts a gem being sent back (precision against the base rate, recall for its own reason), lists the reasons reviewers give that no criterion covers, and tracks acceptance against lint pass rate over time.
3. `python3 tools/rubric.py propose` drafts changes (drop a rule that predicts nothing, promote one that always predicts rejection, add a criterion reviewers keep inventing). It never edits `tools/rubric.json`.
4. The owner reads the drafts and bumps the rubric version by hand.

Two honest limits. The loop needs data: below 10 reviews the report refuses a verdict, and a few dozen are needed before per-criterion numbers mean much. And it carries a Goodhart risk: once authors write to pass the lint, a rising pass rate can hide stagnant quality. The report flags it when the pass rate rises while reviewer acceptance does not. A clean lint is never evidence a gem is good; only a reviewer's check is.

## Briefing an independent reader

An independent read is only as good as its brief. A brief for checking any asserted relation must: give the test, not the author's reasons; require the reader to name each side's referent and the concrete shared case; require the reader to check whether the `applies_when` guards are disjoint before anything else; ask for the strongest 'they are two parts of one coherent thesis' reading and require a verdict against it; ask for errors in both directions, links that do not hold and links that are missing, and report both; and say that a confidence below 0.7 means the item carries a visible `doubt: <confidence> :: <why>` line and is told to the owner. The author does not get to keep a borderline instance unmarked. Before asserting anything, ask yourself what you are hoping is true: both misses were wanting a pair to exist.
