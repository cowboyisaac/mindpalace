---
id: epi.P1
class: incomplete
confidence: 0.6
status: applied
gems: [epistemology.tenets.research-programmes]
steelman: A pre-1.0 palace with few decisions logged may have nothing to measure yet; building the machinery early could be wasted effort.
routing_rule: Add the decision ledger (a prediction, a probability, a date) and report per school how many logged predictions came true against how many fixes were patches. Treat a school as degenerating when fixes outnumber confirmed predictions over a stated window. Change the foundation only by named supersession, never by editing in place.
---

## Claim

The palace has a protected core and an outer belt, but no way to tell whether a school is progressing or only patching.

## Evidence

- Foundation, tenets and rules are already Lakatos's hard core and protective belt. What is missing is his test: a programme is progressive while it delivers novel predictions that come true, and degenerating when it only absorbs failures.
- Lakatos (via the Stanford Encyclopedia): 'a research programme is degenerating if the successive theories do not deliver novel predictions'. Today a finding can be closed by editing a rule, which is a patch, and nothing records whether any prediction was later confirmed.

## Applied 2026-10-19

Built `tools/ledger.py` (add, resolve, due, score, progress): a prediction with a probability, criteria and the principles used, written before the outcome and resolved once. `progress` compares each school's right calls with the findings that were patched, and refuses to give a verdict until 10 predictions are resolved. The ledger is empty, so every school currently reads 'insufficient data'. What remains is entering real predictions.

## Unverified

Whether Lakatos's criterion transfers from physics to principles about decisions. What 'novel prediction' means for a rule such as believability weighting.
