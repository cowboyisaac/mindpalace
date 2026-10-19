---
id: epi.P4
class: incomplete
confidence: 0.6
status: applied
gems: [epistemology.tenets.knowledge-not-luck]
steelman: A second reader costs time (or tokens); many gems may not merit it, and the draft label already warns the reader.
routing_rule: Add `checked_by:` and `checked_on:` to tenets and findings, and require at least one independent check (a second model run or the owner) before `status: accepted`. Report unchecked tenets with a deterministic script.
---

## Claim

Verified quotes show the author's words are exact, but not that my paraphrase or tenet is right; a lucky-correct reading is not knowledge.

## Evidence

- Gettier cases show that a belief can be justified and true yet right by luck. The checker justifies only the quotation. Every paraphrase, plain line, derivation and placement is one pass by one author.
- The Analysis of Knowledge entry: 'there seem to be cases of justified true belief that still fall short of knowledge'. All 16 epistemology tenets, 11 Berkshire tenets and 10 Dalio tenets are single-pass drafts.

## Applied 2026-10-19

Added `checked_by:` (name :: date :: note), `tools/annotate.py check`, and `gems.py unchecked`. A drafter's own check does not count toward acceptance. Today all 54 tenets, foundation principles and findings are unchecked drafts, and the explorer marks them so. What remains is the owner's (or an independent) review.

## Unverified

Whether an independent model pass counts as an independent check, given shared training.
