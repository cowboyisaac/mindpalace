# Bezos school: build and independent audit (2026-10-22)

Status: **draft.** Built by a model from the Amazon shareholder letters, then three independent readers (who had not written it) tested the tenet derivations in both directions, the tension candidates and cross-school leads, and every rule. Fixes were applied by confidence (0.5 and above applied; 0.35 to 0.45 flagged unsure; 0.3 and below left). The owner has not reviewed the individual verdicts.

## Sources

One file: the Internet Archive compilation of the Amazon shareholder letters, 1997 to 2020 (about 49,000 words), all his own writing, so `primary`. There is no separate 2021 letter; the 2020 letter, published in 2021, was his last as CEO. Kept local in the gitignored `sources/bezos/`. Not included: AWS, Kindle, Alexa, logistics and product content, anything outside the letters. The compilation has OCR errors; no quote preserves one.

## Result

10 tenets (6 derived, 4 native), 31 rules, 0 recorded tensions.

- **Derivations (two-sided).** The four natives are correct (Customer obsession, Wander on purpose, High standards, Embrace trends); each names Reality decides or Expected value as closest. Over-derivation: Survival first was attached to Two-way doors and Failure and invention, but the letters never state a ruin bound, only a size relative to the company (2015: failures stay small; 2018: they should grow with the company, with occasional multibillion-dollar failures). Both now rest on Expected value and Reality decides. Under-linking: Reality decides does real work (fast, clear feedback; cash over accounting appearance) and was added to Two-way doors, Failure and invention and Think long term. Disagree and commit stays derived on Expected value alone, flagged at 0.50 (a reader judged it closer to native: the sincere-commitment and escalation norms are a coordination claim). "Be willing to be wrong for years" is not in the letters and was removed from Think long term.
- **Rules.** 21 of 31 were fine; 10 had problems, mostly a prescription borrowed from the sentence after the quote. Three rules were fixed (requote, scope), six flagged unsure, two left. All 31 quotes are verbatim; every letter year was checked against the signature lines and is correct (two readers disagreed about the High standards rules; the source shows they are the 2017 letter and were already cited as 2017).
- **Tensions.** Nine internal candidates, none survived: three branches (one-way vs two-way doors; efficiency vs wandering; the 10% bet vs one-way doors), two reconciled by Bezos in the same passage, the rest not conflicts. Cross-school: close agreement with a16z's results over intentions and with Buffett on cash over accounting appearance (shared parent: Reality decides); not a conflict with Dalio's 5.5.b, Munger's concentrate, or the Stoic play-versus-ball.

## The Bezos and Taleb lead (resolved)

A reader proposed that Bezos's "take a 10% chance of a 100x payoff every time" conflicts with Taleb's "no size of benefit outweighs reaching an absorbing barrier". A second reader tested it and found **branches, 0.8, nothing to record**: Bezos's rule is a repeated experiment whose failures the firm can survive (his own letters say so), and Taleb's paper explicitly excludes the individual firm's bet ("a matter of individual preferences… the focus is on global-systemic harm"). The tension would arise only for a one-shot bet that ends the firm, which Bezos never endorses. The real defect was a scoping flaw: the rule's `applies_when` omitted the survivable-failure condition that lived only in the tenet and in the letters. Fixed.

## Leads, not findings

- The earlier removed false clash (Andreessen's product/market fit against Horowitz's data you do not have) is not a Bezos pair. Horowitz's warning about data a team already has and Bezos's "surveys can become proxies for customers" are a close agreement (0.65).
- `owner-must-understand-the-customer` and the Resist proxies tenet share a section; filed under different tenets, defensible.

## Patterns

Short quotes with prescriptions borrowed from the next sentence were the main rule defect. Survival first is over-applied when a tenet is about proportion to a firm's size and not about ruin. "Same principle" across schools often hides a different object (a company, a person).
