---
id: epi.P6
class: incomplete
confidence: 0.55
status: applied
gems: [epistemology.tenets.reflective-equilibrium]
steelman: A formal revision log adds bureaucracy to something currently done by editing and git history.
routing_rule: Add a `revises:` field for a superseding gem naming what it replaces and which was revised, principle or judgment, with a reason; add `gems.py history` to list supersessions. Git history is the audit trail, so the field only needs to point at it.
---

## Claim

When a case contradicts a principle there is no record of which was revised, and so the palace cannot show how it improves.

## Evidence

- Reflective equilibrium is the mutual adjustment of principles and judgments. The self-improvement loop the owner wants is exactly this, but supersession is only a convention and has no tool or record.
- Reflective equilibrium: 'the method of reflective equilibrium is the mutual adjustment of principles and judgments in the light of relevant argument and theory.' The tools can list a gem's dependents but cannot record that a gem was superseded and why.

## Applied 2026-10-19

Added `revises:` (gem :: principle|judgment :: reason). `check` rejects a bad target or kind, errors on a gem marked superseded that nothing revises, and warns when a revised gem is not yet marked superseded. `gems.py history` lists revisions; the explorer shows them. None recorded yet.

## Unverified

How often principles are actually revised in practice; the log may stay empty for a long time.
