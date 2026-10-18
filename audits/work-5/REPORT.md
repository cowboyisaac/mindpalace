# Pilot report: Work 5 (Believability weight your decision making)

Scope: 29 gems (1 top, 7 mid, 21 sub), 6 open findings, 6 divergence runs. Date 2026-10-18.

## Did the schema support audits?

Partly. Each instrument caught different things.

| Instrument | Caught | Missed |
|---|---|---|
| Structural scans | `5.2.b` is the foundation of 7 other gems, so audit it first; 25 of 29 gems state no falsifier; 0 cite data | Anything that depends on data sources or on judgment of adequacy |
| Axis table | 7 axes with opposing gems; 1 (`inclusion-vs-efficiency`) has no gem stating a routing rule | It reports 6 of 7 axes as "routed-by-text", which only means a rule exists, not that it decides anything |
| Divergence test | The proportionality gap (F5) and the collapse of 5.2.b's reasoning criterion (F1) | Power: n = 3 per scenario |
| Reading source text | F2 and F6, which need appendix passages | Anything outside the pages read |

## Schema gaps found

1. No edge for dependence on a data source, so F2 is invisible to the cycle check.
2. `routes` records that a rule is stated, not that it is adequate. The tension view overstates coherence until divergence results are attached to it.
3. Axis tags, kinds and paraphrases are one pass by one author. No agreement measure yet.
4. Steelmen in the findings are mine, not an independent adversary's.

## Not done

- A second independent enrichment pass over the 29 gems, to measure agreement on axes and kind.
- An adversary pass over the findings.
- The `Unverified` items: Work 6 and 9, the appendix, and Life 5 (F1, F4, F5).
- Everything outside chapter 5 (about 500 gems remain).
