# Naval school: build and independent audit (2026-10-22)

Status: **draft.** The school was drafted by a model, then three independent readers (who had not written it) tested its tenet derivations in both directions, its candidate tensions, and every rule for fit, filing and speaker. Fixes were applied by the confidence rule (0.5 and above applied; 0.35 to 0.45 flagged unsure; 0.3 and below left, listed here). The owner has not reviewed the individual verdicts.

## Sources

Naval's own site (nav.al): edited podcast transcripts of his conversations, mostly with Nivi, marked `transcript`; his 2008 Life Formulas notes, his own writing and the only `primary` source; a Tim Ferriss Show transcript (#473); and The Almanack of Naval Ravikant by Eric Jorgenson (free at navalmanack.com), a compilation of Naval's tweets, podcasts and essays edited for clarity, so marked `transcript`. Kept local in the gitignored `sources/naval/`. Not included: the original How to Get Rich tweetstorm on X (not retrievable as text), the Knowledge Project transcripts (not available in full), pages that are David Deutsch science conversations, and everything technology-specific.

## Result

10 tenets (5 derived, 5 native), 30 rules, 0 recorded tensions.

- **Derivations (two-sided).** No under-linking was found: both natives are correct. Over-derivation was the issue: three strategy tenets (Specific knowledge, Make your luck, Foundations first) rested on Expected value alone and would hold with it deleted, so they became native with the closest principle named. Four derived tenets lost a padding parent (Avoid ruin and Own your name keep Survival first only; Judgment times leverage and Play long games keep Expected value only, the last flagged at 0.55 because half of it is a value). Reject most advice follows from Trust testimony and Bayesian (survivorship is a source-reliability defeater).
- **Rules.** 13 of 31 were fine, 18 had problems. Applied at 0.5 and above: one rule deleted because the quoted line was Nivi's, not Naval's; one added clause removed; two requotes; one rule swapped to Naval's own tweet. Flagged unsure, not rewritten: 9 rules. Left unchanged: 4. A scripted speaker check found one real conversation-quote of Naval's tweet by Nivi (already flagged); the other apparent non-Naval hits were Almanack headings.
- **Tensions.** Seven candidates were tested and none survived: three reconciled by Naval in the same passage, one pair of branches (hustle early, slow down once you have leverage), three not conflicts. The suspected tension between happiness as a trained skill and "give up on self-improvement" is reconciled in his own words: it is "practiced and effort-based" and "happened through realizations".

## Leads, not findings

- **Dalio 5.3.b against Naval's reject-most-advice** (0.45). Shared case: a founder disagrees with a better-credentialed adviser after listening. Dalio's rule sits inside a believability protocol with a decider and his test of three successes plus a causal explanation answers Naval's survivorship worry. Not recorded.
- **Almanack-tweet convention (owner's decision).** Four rules quote Naval's own tweets as reprinted in the Almanack and are marked `transcript`; a tweet is his own writing, so `primary` could fit: `take-business-risks-under-your-own-name`, `judgment-requires-experience-but-foundational-skills-build-i`, `leverage-multiplies-your-judgment-good-or-bad`, `your-specific-knowledge-feels-like-play-to-you-and-looks-lik`. Left unchanged until decided.
- Naval's disagreements across the corpus are changes of emphasis across pages and years, not clashes between rules.

## Patterns

Expected value as the lone parent is weak: it only does work when the tenet uses a distinctive move (later effects, value of information, a Survival bound). Interview pages need a speaker check: Nivi's summaries read as Naval's. Quotes that open with a pronoun or connective may lack their referent (judgment, not lint). The shared quote finder was fixed along the way: it now splits at headings, clause colons and speaker labels, with a regression test.
