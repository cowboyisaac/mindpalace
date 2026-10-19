---
id: work5.F2
class: circular
confidence: 0.55
status: open
gems: [dalio.rules.work.5.4.d, dalio.rules.work.5.2.b, dalio.rules.work.5.1.b, dalio.rules.work.5]
steelman: Believability is not peer opinion alone. The appendix says Bridgewater also collects reviews, tests and the choices people make, combines them with algorithms "based on stress-tested logic", and has employees vet that logic. Recorded outcomes (5.4.d) anchor the score.
routing_rule: Candidate: publish the weight given to outcome-based versus opinion-based inputs, and score raters by how well their ratings predict later outcomes, so a rater's believability is earned from outcomes and not from other raters.
---

## Claim

The input to believability weighting is substantially other people's opinions of each person, while the chapter says opinions are often bad and that the criteria must be objective and trusted by everybody.

## Evidence

- Chapter intro (p.262): the scores are determined by "a mixture of ratings, both from peers and tests".
- Appendix, Dot Collector (p.370): participants continuously record assessments of each other as positive or negative "dots" on several dozen attributes. Appendix, Baseball Cards (p.371): the data also include reviews, tests and choices; the algorithm's logic is vetted by the people it rates.
- 5.1.b says opinions are cheap and often bad. The chapter intro (p.261) says the criteria "must be objective and trusted by everybody".
- Mechanical check: `tools/gems.py check` finds no dependency cycle, because the dependence runs through a data source and the gem schema has no edge for that. Recorded as a schema gap in `audits/work-5/REPORT.md`.

## Unverified

The relative weight of peer dots versus tests and outcomes. The text I have does not give it.
