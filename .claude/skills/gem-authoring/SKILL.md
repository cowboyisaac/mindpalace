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
