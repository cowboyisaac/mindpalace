# Pilot report: Work 5 (Believability weight your decision making), rewritten 2026-10-19

Scope: 29 gems (1 top, 7 mid, 21 sub). **0 open findings.** This report was rewritten after an independent read found that the pilot's six findings, and most of the clashes they were built on, did not hold up against the source text. They have been removed (recoverable from commit `7184e51`). Status: draft, one independent reader, not yet reviewed by the owner.

## What the pilot got right

- `5.2.b` is the foundation of 7 other gems, so it is the first to audit.
- The three divergence scenarios are a smoke test (n = 3 per scenario), not evidence.
- The steelmen were mine, not an independent adversary's.
- A real schema gap: there is no edge for dependence on a data source.

## What was retracted, and why

| Finding | Verdict | Why |
|---|---|---|
| F1 novice path | does not hold | The path is in the text: 5.2.c tells the evaluator to test the theory, 5.2.e that a good ear can hear reasoning, 5.3.b that the student appeals to believable people. Built on false clashes and a scenario that stipulated the Responsible Party "cannot fully judge the technical argument". |
| F2 believability inputs | holds in part | The weight of peer ratings against tests and outcomes is never given. "Circular" was not shown. |
| F3 no falsifier | holds in part | The support is one anecdote and "we have found". "Unfalsifiable" was wrong, and "25 of 29 gems state no falsifier" counted a blank field in our own gems, not a property of the book. |
| F4 override authority | holds in part | There is a real gap (below). 5.5.b and 5.5.d do not clash: 5.5.d is advice on when not to use 5.5.b's option. |
| F5 proportionality | does not hold | The judges saw only the 29 gems. Life 5.7 (p.179) says to weigh the marginal benefit of more information against the cost of waiting, and 5.5.a and 5.6.a give an arbiter. |
| F6 confidence unscored | does not hold | 5.2.f is about labelling a suggestion versus a conviction. 5.4.c is about self-assessment of one's own traits. Different referents, and Dalio never promises scoring. |
| F7 tail-risk constraint | holds in part | Dalio qualifies long-odds bets with "as long as you can also cover the loss" (p.179), and the gem used only a summary list that dropped the clause. |

## Leads, not findings

What survives is a question to put to the source or the author, not a defect. None has been checked beyond one reader.

1. The chapter says the decision type decides whether the weighted vote supersedes the Responsible Party (p.260) but never lists the types. Recorded as a tension between `5.5.b` and the chapter intro.
2. How much peer ratings count against tests and outcomes in a believability score is not stated.
3. Support for "believability weighting beats the boss or an equal vote" is one 2012 anecdote plus "we have found".
4. Survivability is one clause ("as long as you can cover the loss") and is not turned into a worst-loss budget.

## Divergence runs

The scenarios stipulated facts (for example that the Responsible Party cannot judge the argument) and the judges saw only the gems, so the runs measure the test design, not Dalio. Do not cite their results.

## Lessons recorded elsewhere

Findings inherit the errors of the clashes under them; gem paraphrases drop qualifiers that sit in the body text; and counts of blank fields in the gems describe our gems, not the author. See `audits/clash-reaudit/REPORT.md` and the clash test in `.claude/skills/gem-authoring/SKILL.md`.
