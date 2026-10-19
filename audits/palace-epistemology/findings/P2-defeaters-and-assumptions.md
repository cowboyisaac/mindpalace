---
id: epi.P2
class: incomplete
confidence: 0.6
status: open
gems: [epistemology.tenets.underdetermination]
steelman: More fields cost the owner effort per gem; a single falsifier may be enough for most principles.
routing_rule: Add two optional lists to gems: `assumes:` (auxiliary assumptions the falsifying test needs) and `undercutters:` (what would show the evidence unreliable without contradicting the claim). Have `check` warn on a falsifier with no stated assumptions for empirical claims.
---

## Claim

A gem's single falsifier hides the assumptions a test depends on, and cannot tell a rebutting defeater from an undercutting one.

## Evidence

- A failed test refutes a bundle: the claim plus everything assumed to run the test (Duhem). And evidence can be defeated two ways: by evidence against the claim, or by evidence that the source of the evidence is unreliable.
- The testimony entry speaks of an 'undefeated defeater'. The underdetermination entry says the evidence 'may be insufficient to determine' what to believe, and that a failed prediction can be absorbed elsewhere in the bundle. The schema has one free-text `falsifier` per gem.

## Unverified

Whether SEP has a dedicated defeaters entry (the agent found none; the closest is Defeasible Reasoning, not downloaded).
