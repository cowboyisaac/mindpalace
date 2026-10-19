---
id: epi.P5
class: incomplete
confidence: 0.5
status: applied
gems: [epistemology.tenets.coherence]
steelman: Anchors can be trivial (any quote will do); a count of quotes does not show a tenet is true.
routing_rule: Add a deterministic check that every tenet has at least one rule with a verified quote, or a logged decision, and warn otherwise. Report anchors per tenet in `gems.py usage`.
---

## Claim

The checker enforces the dependency structure (foundationalism) but not that each tenet touches the world, so a coherent set could float free.

## Evidence

- The isolation objection says a coherent system can have rivals that are equally coherent and incompatible with it. Reflective equilibrium answers by anchoring to initial judgments outside the system.
- Coherentism entry: 'For each coherent system of beliefs there exist, conceivably, other systems that are equally coherent yet incompatible with the first system.' Reflective equilibrium: 'Initial judgments anchor reflective equilibrium to something outside itself.' Today every tenet does have rules under it, but nothing requires it.

## Applied 2026-10-19

`check` now warns about any tenet with no rule or quote under it. No tenet triggers it today.

## Unverified

Whether a decision log will come to count as an anchor in the same sense as a quotation.
