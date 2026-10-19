# Re-audit of the authored clashes (2026-10-19)

Status: **draft, my own audit finding.** One independent reader, who had not written the clash reasons, applied the clash test (see `.claude/skills/gem-authoring/SKILL.md`, "Writing a clash") to all 19 authored clashes using the surrounding source text. I checked that the 13 passages it cited are verbatim in the local sources and read the three Berkshire pairs myself; I did not re-read the others. The owner has not reviewed these verdicts. At the owner's direction on 2026-10-19 all 17 not-a-clash pairs were deleted; the two routed pairs were first kept as tensions (`weighs:`) and then removed the same day: both turned out to be a general rule and its conditional branches, not something to weigh (peacetime and wartime have disjoint conditions; Dalio's 5.5.b is a branch under the chapter's decision-type rule). The owner caught the first of these. The lead that the decision types are never listed stays in `audits/work-5/REPORT.md`.

## Why this was done

The owner read the product/market-fit vs "data you have" clash and found it incoherent: Andreessen names the goal (the market's real pull), Horowitz warns that existing usage data is a narrow proxy for that market. The clash had conflated "the market" with "the data". `gems.py check` accepted it because it only checks that two gems sit on opposite poles of an axis. It does not check logic.

## Result

17 not a clash, 2 real-but-routed (the author already gives a rule for choosing), 0 real contradictions.

| Pair | Verdict | Confidence | Why, in one line |
|---|---|---|---|
| Andreessen PMF-first vs Horowitz data-you-don't-have | not a clash (removed) | owner | goal vs a proxy for it |
| Andreessen market-over-team vs Horowitz find-vs-maximize | not a clash | 0.85 | what predicts a startup's outcome vs which CEO finds vs exploits a product cycle |
| Horowitz peacetime vs wartime | routed | 0.65 | Horowitz defines when each mode applies and names the skill of choosing |
| Horowitz wartime vs Andreessen local-knowledge | not a clash | 0.85 | one firm in a crisis vs how an economy should be planned (paraphrase stretched a quote about economic systems) |
| Buffett margin-of-safety vs Munger markets-mostly-efficient | not a clash | 0.92 | a purchase filter vs a base rate; Munger says "partly efficient and partly inefficient" |
| Munger circle-of-competence vs multidisciplinary-models | not a clash | 0.93 | where you act vs what you think with |
| Munger concentrate vs Buffett avoid-leverage | not a clash | 0.88 | sizing your own capital vs borrowing; one actor can do both |
| Dalio 5.1.a vs 5.2.c | not a clash | 0.90 | repeated failure and insisting vs an untried but testable theory |
| Dalio 5.1.a vs 5.2.e | not a clash | 0.88 | "failed repeatedly" is not "inexperienced" |
| Dalio 5.2.f vs 5.4.c | not a clash | 0.85 | stating confidence vs the listener's skepticism of self-reports |
| Dalio 5.3.b vs 5.2.e | not a clash | 0.70 | a conduct rule for a stalled argument vs how to spot a good newcomer; the cost to a right newcomer is a trade-off |
| Dalio 5.4.a vs 5.2.e | not a clash | 0.80 | "not believable" is not "inexperienced" |
| Dalio 5.4.a vs 5.6.b | not a clash | 0.90 | getting the best answer vs education and cohesion (Dalio separates them in 5.6.a and 5.6.b) |
| Dalio 5.4.b vs 5.6.b | not a clash | 0.92 | random probing vs deliberate inclusion |
| Dalio 5.5.a vs 5.6 | not a clash | 0.93 | both depend on how important the matter is |
| Dalio 5.5.b vs 5.5.d | not a clash | 0.93 | a permission and advice on when not to use it |
| Dalio 5.5.b vs 5 (intro) | routed | 0.60 | the override depends on decision type, which the text names but does not fill in |
| Dalio 5.6.c vs 5.6 | not a clash | 0.90 | holding an opinion vs asking until it makes sense, on important matters only |
| Dalio 5.6 vs 5.7 | not a clash | 0.90 | understand the reasoning, then accept the outcome of a fair system |

## What the pattern says

Most of these were trade-offs or two halves of one piece of advice, not contradictions. Some are still useful as **tensions** (a practitioner needs a rule for sizing a bet, or for who decides when a debate stalls), which is a different thing from a clash. The palace currently has one relation for both. Splitting them (clash = cannot both hold; tension = both hold but need weighing) is a schema decision for the owner.

Recurring reasons a clash was not one:
1. **Different verbs.** One gem governs what you may say, learn or ask; the other what you do or accept.
2. **Label vs trait.** "Not believable", "inexperienced" and "failed repeatedly" were treated as one predicate.
3. **Filter vs frequency.** A rule about when to act does not assume how often the chance appears.
4. **Scope slip in the paraphrase.** The gem's `prescribes` stretched its quote.
5. **The author's own aim or bound.** The paragraph around the quote names when each applies.
6. **No shared concrete case.** Write one situation where both applies_when clauses hold and a single actor cannot do both.

## Possible real clash hiding behind a wrong one

The reader noted that Andreessen says in a great market "the team is remarkably easy to upgrade on the fly", which sits against Horowitz's preference for keeping the founder-CEO after product/market fit. Neither line is in the current gems. This is a lead, not a finding.

## Caveats

One independent reader, not two. Strict testing can also over-reject: "both can be true" is easy to satisfy for any trade-off. The lowest-confidence verdicts (Dalio 5.3.b vs 5.2.e at 0.70, the three routed or borderline pairs) deserve the owner's own read.
