---
id: a16z.tenets.security-before-speed
title: "Do not trade security for speed in systems that cannot recover from failure"
name: "Security before speed"
plain: In systems where one bug can lose everything, make them correct before making them fast.
layer: tenet
grounding: derived
status: proposed
kind: heuristic
provenance: a16z
ref: Tenet 11
applies_when: you build or choose a system that holds value and cannot undo a failure
prescribes: optimize for security and developer experience before incremental speed, and rely on formal verification for systems too complex to trust otherwise
evidence: none
because: [foundation.survival]
uses: []
axes: []
routes: []
claims:
falsifier: Systems that ship faster with weaker verification do better over their lifetimes once breaches are counted.
created: 2026-10-19
---

A security failure in a system that holds value is irreversible, which is the survival constraint applied to engineering: remove the worst case before optimizing the average. Draft: my derivation, not yet reviewed.
