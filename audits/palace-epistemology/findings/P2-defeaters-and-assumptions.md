---
id: epi.P2
class: incomplete
confidence: 0.6
status: applied
gems: [epistemology.tenets.underdetermination]
steelman: More fields cost the owner effort per gem; a single falsifier may be enough for most principles.
routing_rule: Add two optional lists to gems: `assumes:` (auxiliary assumptions the falsifying test needs) and `undercutters:` (what would show the evidence unreliable without contradicting the claim). Have `check` warn on a falsifier with no stated assumptions for empirical claims.
---

## Claim

A gem's single falsifier hides the assumptions a test depends on, and cannot tell a rebutting defeater from an undercutting one.

## Evidence

- A failed test refutes a bundle: the claim plus everything assumed to run the test (Duhem). And evidence can be defeated two ways: by evidence against the claim, or by evidence that the source of the evidence is unreliable.
- The testimony entry speaks of an 'undefeated defeater'. The underdetermination entry says the evidence 'may be insufficient to determine' what to believe, and that a failed prediction can be absorbed elsewhere in the bundle. The schema has one free-text `falsifier` per gem.

## Applied 2026-10-19

Added optional `assumes:` and `undercutters:` lists, shown in the explorer. Filled for the three foundation principles and for the Kuhn tenet, the one empirical claim with a falsifier. `gems.py gaps` now counts empirical claims that state a falsifier without assumptions (0 today).

## Unverified

Whether SEP has a dedicated defeaters entry (the agent found none; the closest is Defeasible Reasoning, not downloaded).
