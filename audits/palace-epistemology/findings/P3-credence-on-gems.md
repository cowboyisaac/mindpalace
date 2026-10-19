---
id: epi.P3
class: incomplete
confidence: 0.55
status: applied
gems: [epistemology.tenets.proportion-belief-to-evidence]
steelman: Numbers on principles can be false precision; a gem with `credence: 0.7` that was never updated by anything would mislead.
routing_rule: Add an optional `credence:` with a date and a basis, changed only by a logged event (a finding, a ledger outcome, a clash resolved), and have the explorer show the history. Accept a gem only by a stated credence threshold plus a named kind of evidence that would reopen it.
---

## Claim

Gems carry a status (proposed, accepted) but not a degree of confidence that moves with evidence.

## Evidence

- The foundation principle says to hold beliefs as credences updated by how diagnostic the evidence is. The palace itself only has a two-state flag, which is a coarse stand-in.
- Hume: 'A wise man, therefore, proportions his belief to the evidence.' The schema has `confidence` on findings (0.5 to 0.8) but none on the principles themselves.

## Applied 2026-10-19

Added `credence_log:` (date | probability | basis, dates in order) and `tools/annotate.py credence`. Acceptance is gated: `status: accepted` now requires a credence entry, a `reopen_if:` and a check by someone other than the drafter. No credence has been set, because inventing numbers would be false precision; the explorer shows 'No credence logged yet'.

## Unverified

How to set a first credence honestly without a ledger of outcomes.
