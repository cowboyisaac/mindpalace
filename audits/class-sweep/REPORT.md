# Class sweep after the false-clash finding (2026-10-19)

Status: **draft, my own audit record.** One reader checked each class independently of the model that asserted the relations; I verified that the passages the readers cited are verbatim in the sources and spot-read some pairs. The owner has not reviewed the individual verdicts.

## The trigger and the rule

The owner found one clash that was logically incoherent (it conflated the market with the data you have). An independent re-audit found 17 of 19 authored clashes were not clashes. The owner's rule, now in `AGENTS.md`: every state of the repo must be coherent, one problem means fixing its whole class, and a surface that cannot be made coherent is removed.

The class: relations a model asserted and nobody independently checked. `gems.py check` only validates structure.

## What was swept and what changed

| Surface | Independent verdict | Change |
|---|---|---|
| Authored clashes (19) | 17 not a clash, 2 routed tensions | All 17 deleted. The 2 were first kept as tensions (`weighs:`), then removed after the owner pointed out that peacetime and wartime are two branches of one thesis and that 5.5.b is a branch under the chapter's own rule. The `weighs:` field and the clash/tension split stay in the schema and UI with no instances today. |
| Audit findings on Dalio and tail risk (7) | 3 do not hold, 4 hold only in part | All 7 removed. What survived is listed as leads in `audits/work-5/REPORT.md`. |
| Tenet derivations from the foundation (24) | 3 follow, 5 need a stated premise, 7 had the wrong parent, 9 do not follow | 9 became native with the missing premise stated; 7 re-parented with new notes; 5 got the extra premise written in. |
| Axes, pole tags and routes (13 axes, 65 tags, 10 routes) | 5 axes conflate two things, 6 tags do not address their axis, 3 routes state no rule | 6 axes removed (5 conflated, 1 left with an empty side), 33 tags and 5 routes removed. 7 axes remain. Both Horowitz mode gems marked as routers, since their own conditions are the criterion. |
| Rubric `rests_on` mapping (15 criteria, 6 mechanisms) | 7 criteria justified, 5 weak, 3 wrong | 3 criteria now say they are conventions with no foundation parent; weak links corrected. |
| Rule-to-tenet filing (Berkshire 49, a16z 30) | 72 fit, 7 weak or misfiled | 2 rules re-filed. The other 5 are defensible and left, with the reader's confidence of 0.35 to 0.6. |
| Explorer wording | n/a | "The text gives no rule" was inferred from a missing tag. It now says no gem is marked as stating one, and that this records what was checked. |

## A second miss, and what it showed

I kept the two routed pairs because the reader scored them only 0.60 to 0.65 and the new `weighs:` field needed instances. That is the failure: keeping a borderline instance to justify a surface. The guard test (are the two `applies_when` guards disjoint?) would have removed both. The owner then chose how to treat borderline items: keep them, flagged. 18 items the readers scored below 0.7 (10 tenet derivations, 5 rule filings, 3 axis tags) now carry a `doubt: <confidence> :: <why>` line, are shown as unsure in the explorer and listed first in the Review tab, and my confidence is logged with each review verdict and scored against the owner's. Changes: the clash test now starts with that guard check; every `opposes:` and `weighs:` reason must start with `Case:` and name one concrete situation where both passages apply at once (`gems.py check` enforces the form, the independent reader tests the case); an unmarked borderline pair is not allowed; and the briefing for an independent reader is written down in the authoring skill. Rubric version 3.

## The Tensions tab, a surface-level miss (same day)

The owner read the Tensions tab and found nothing actionable. Reading it as a user, every card said "No clash or tension to weigh has been recorded" under a tab called Tensions, the Findings tab read "No findings match" in every school, and the intro described clashes that no longer existed. An independent reader tested the seven axes against the owner's criterion (a real tension needs a conflict case, a case where both are right, and what decides): none passed cleanly, 3 were decision tables, 1 was not an opposition (market vs people, removed), and 3 were weak at 0.5 to 0.7. The same reader wrote usable guidance for every axis once the passages were organized by situation.

Classes of problem found:
1. **Husk after deletion.** I removed the content (clashes, findings) and swept the wording, but not the purpose of the surfaces built for it.
2. **Organized by my schema, not the reader's situation.** Axes and poles are my taxonomy; a reader arrives with a situation.
3. **Opposition assumed, not shown.** Poles imply rivals; the sources mostly give a conditional policy or a procedure.
4. **Status text about my own records** ("the text gives a rule; not yet tested") instead of insight.
5. **Supply-driven surfaces.** The tab existed because the data model had fields for it, with no stated job and no test that it delivered one.

Changes: the tab was reworked into situation cards (later renamed back to Tensions at the owner's preference, since the name is clearer) (each question with when it applies, what to do and the author's words), the Tensions status noise is gone, tabs with nothing to show are hidden, the market-vs-people axis is removed, and AGENTS.md says every surface states a job and that a real tension needs the three-part test. The Map was audited the same day. Used for the one job it could plausibly do (what breaks if Bayesian is wrong?), it highlights a cluster of unlabelled dots, while the detail panel already lists what relies on a gem by name with a count (and My principles gives counts by school), so the panel does that job better. On the foundation map 3 of 14 principles are connected hubs and about 25 dots are anonymous. Its other controls were husks: Clashes and Tensions-to-weigh lines (none exist), Focus on one tension (which draws decision tables as two opposing columns), Book outline outside Dalio, and a legend line about findings. Those are now hidden when there is nothing behind them, and the overview's "Foundations other gems rest on" (which listed tenets) now says "The gems most others rest on". The owner then retired the Map: the whole surface and its code were removed.

## Two proposed principles, audited before adding (2026-10-20)

The owner proposed that dealing with reality and judging the process rather than the result belong in the foundation. I drafted both and had an independent reader test them before anything was re-parented. Findings: "Judge the process" duplicates "Knowledge, not luck" (which already states the same distinction for decisions) plus Bayesian, and no tenet follows from it, so it was merged into "Knowledge, not luck" as a clause. "Reality decides" is a premise that Checkable method, Test by refutation and Bayesian presuppose; its belief half duplicates Checkable method and its distinct content is the plan and fast-feedback half, so it was kept rewritten, and only Dalio's Reality first gained it as a parent (0.65). It does not make market-first, Mr. Market, margin of safety, improvement-loop or designed-machine derived. No real conflict was found, including with a16z's judge-by-results and Berkshire's price-is-not-value. The owner's phrase "the market is the reality" mixes customer behavior (the verdict in product markets) with the quoted price (an offer, in investing). Whether Reality decides is fundamental stays the owner's call (0.55). A Stoicism school is still an open option.

## Missed links: the audit that only looked one way (2026-10-22)

The owner pointed out that Berkshire's Patient concentration is just Expected value under a ruin bound, and that I had missed it. The cause: after the false-derivation audit, every reader was briefed to reject any link that needed an extra premise. That is an audit of errors of commission only, and it left errors of omission to pile up: tenets dumped in `native`, links between schools lost. The fix was a two-sided audit. An advocate looked for the links the strict audits missed, then a skeptic attacked each one with three tests: does the foundation principle do real work (delete it and see if the prescription changes), is a value smuggled in as a plain fact, and does the parent apply outside its own assumptions.

Of 18 proposed changes, 5 held, 7 held with fewer parents, and 6 failed. Applied: six tenets became derived (Transparency, Mr. Market, Patient concentration, Peacetime/wartime, Results/local knowledge, Accept what is), each at 0.5 to 0.55 and flagged unsure; four gained parents (Disagree then commit, Improvement loop, Attack your ideas, Distrust the story). Rejected: Durable advantage, Judgments not events, Rehearse adversity and Remember mortality stay native (their headline is the premise); Believability, Distrust yourself and Owner earnings keep their parents. Every remaining native tenet now starts its note with the closest foundation principle and what is left over, and `gemlint.py` checks that form. Tame the passions stays native (the skeptic's verdict was only 0.4).

The advocate also found the cross-school families the owner described. Expected value: Weigh the odds, Fit the role, Patient concentration, Peacetime/wartime, Accept what is. Survival first: Avoid ruin, Margin of safety, Patient concentration. Suspect your favorites with Hear both sides: Distrust yourself, Attack your ideas, Know your biases, Disagree then commit, Transparency. Reality decides: Reality first, Results/local knowledge. Source reliability: Believability, Distrust the story. Expected value is the usual padding parent: it does real work only when it supplies a stopping or comparison rule, and is vacuous when a domain claim already says "this works". The owner should decide how Reality decides' "proxy" clause is read, since it pulls opposite ways on Owner earnings (cash is the real quantity) and Mr. Market (price is feedback you may overrule).

## Bezos and Taleb, and what the foundation learned (2026-10-22)

Two more schools went through the full process (three independent readers each, two-sided derivation audits, fixes by confidence). Results are in `audits/bezos/REPORT.md` and `audits/taleb/REPORT.md`. Across both: Survival first is over-applied when a tenet is about proportion or scope and not ruin; Expected value as a lone parent is weak; Reality decides was under-linked (fast, clear feedback; cash over accounting appearance). A suspected Bezos-versus-Taleb clash was tested and resolved as branches: Bezos's bet is a repeated experiment a firm can survive, Taleb's paper excludes the individual firm. Open for the owner, from Taleb: four caveats to foundation principles (estimability under fat tails, Survival first when every option carries ruin chance, whether Survival first constrains action and not belief, and the ledger's Brier scoring needing a survival filter), and whether to model a cross-school tension between Taleb's precaution and a16z's rule against it.

## What still rests on one reader

Every verdict above is one independent reader, and strict testing can over-reject. The lowest-confidence calls (several derivations at 0.5 to 0.65, three clashes at 0.70 or below) deserve the owner's own read. The re-grounded and re-parented tenet notes are transcribed from the readers' statements and are drafts.

## Patterns that recurred

- Bayes was used as a catch-all parent when a more specific foundation principle existed.
- A general principle licenses any contingent rule ("it depends, and expected value decides"); the domain claim is the real content and makes the tenet native.
- Paraphrases drop qualifiers that sit in the body text, so "the text is silent" was often "the gem is silent".
- Axis questions conflated two referents, or mixed a belief about the world with a rule for acting.
- Counts of blank fields in our own gems were presented as defects of the author's text.
