# Taleb school: build and independent audit (2026-10-22)

Status: **draft.** Built by a model from Taleb's freely published writing, then three independent readers tested the derivations in both directions, the tensions and leads, and every rule. Fixes applied by confidence (0.5 and above applied; 0.35 to 0.45 flagged unsure; 0.3 and below left). The owner has not reviewed the individual verdicts.

## Sources and what is missing

Built only from freely and legitimately published writing, kept local in the gitignored `sources/taleb/`: The Precautionary Principle (with Application to the Genetic Modification of Organisms) by Taleb, Read, Douady, Norman and Bar-Yam (2014, **co-authored**, arXiv); The Fourth Quadrant and Understanding is a Poor Substitute for Convexity (Edge.org, read from Internet Archive copies); The Most Intolerant Wins (a chapter of Skin in the Game, posted free on Medium); and the monograph Statistical Consequences of Fat Tails, prose passages only. **Not included: his five main books** (Fooled by Randomness, The Black Swan, Antifragile, Skin in the Game, The Bed of Procrustes), which are copyrighted. Several tenets rest on ideas the books develop (the barbell, antifragility, the full skin-in-the-game symmetry argument); to add them, run `python3 tools/ingest.py book.pdf --school taleb --name SLUG` on your own copies.

## Result

8 tenets (5 derived, 3 native), 32 rules, 0 recorded tensions.

- **Derivations (two-sided).** Four of the six originally derived tenets were Survival first with a domain scope. Changes: Prove it safe lost Evidence duty (it shares only the word); Calm is not safety gained Knowledge, not luck; Keep options open gained Reality decides; Subtract first gained Suspect your favorites (flagged 0.55, since remove-before-add rests on a domain claim); Map your ignorance became native (it extends and in part challenges Bayesian and Expected value inside fat-tailed domains; closest principle Keep alternatives alive). Share the downside and Intolerant minority stay native with closer principles named. Ruin is forever was rescoped to collective, systemic ruin, with the "infinite cost" step attributed to the co-authored paper and flagged as a value beyond Survival first.
- **Rules.** 11 of 32 were fine, 21 had problems. Every quote is verbatim; the defects were snippets (anecdotes, captions, a list heading) carrying a general imperative from the neighbouring sentences, and the precautionary principle's restriction to systemic, irreversible risk being dropped from some titles. Applied at 0.5 and above: 15 rules; five flagged unsure; two left. All seven rules from the co-authored paper are now `source_kind: secondary`, because the co-authors cannot be separated from Taleb inside it.
- **Tensions.** Five within-school candidates, none survived (guards disjoint by design: the author states his own boundaries, local against systemic, individual against collective, nuclear against GMOs).

## Cross-school findings

- **Taleb's precaution against a16z's rule against precaution: tension to weigh, 0.62, not recorded** (below 0.7; and the schema does not hold cross-school pairs). The guards overlap: a16z's rule is about weighing a new technology's harms against doing nothing, and its manifesto lists "existential risk" among bad ideas with no carve-out ("jettison with extreme prejudice"). Taleb restricts precaution to systemic, irreversible, fat-tailed risks and says benefits cannot offset ruin. They agree on civilian nuclear power, the one worked case. They would differ on a case a16z never addresses, such as a global release of a self-propagating engineered organism. A reader could equally say a16z attacks only the naive principle, which Taleb also rejects. Owner's call whether to model cross-school tensions.
- **Skin in the game and Naval's Own your name:** close agreement (0.8); Taleb states it as institutional design, Naval as career advice.
- **Barbell against Berkshire's Patient concentration:** untestable here (the barbell is in the books); a possible real tension, since Taleb distrusts the confidence "clearly excellent opportunity" requires.
- Closest agreement elsewhere: Keep options open with Bezos's Failure and invention (the same convex shape, capped downside and open upside); Calm is not safety with Berkshire's Margin of safety.

## Caveats the school exposes to the foundation (leads for the owner)

1. **Survival first, assumption 3 ("the worst case can be estimated"):** fat tails break it. The paper's answer is to bound the worst case by payoff structure, not by estimate.
2. **Survival first with Expected value when every option carries some ruin chance:** "discard options over the limit" leaves nothing; a rule such as Roy's is needed.
3. **Calibration:** the monograph says "miscalibration may be a good idea if it reduces the odds of being absorbed" and that Brier scores mistrack fat-tailed payoffs. One reading: belief stays calibrated while action under asymmetric loss behaves as if the tail were bigger, so Survival first constrains action, not belief. The ledger's Brier scoring may need a survival filter, since a ruined agent's record is meaningless. A judgment (0.6), not an edit.
4. **Expected value's "probabilities can be estimated":** with fat tails even the mean can be unestimable, which is broader than "deep uncertainty".

## Patterns

Tenet prose credited Taleb with the co-authors' claims and scope. Rules attach to tenets by theme, not by derivation. The school's real novelty (change the payoff, do not improve the forecast; fat-tail estimability) is only half represented by the rules, since the 1/N many-small-trials rule and "convexity is easier than knowledge" are not yet among them.
