---
id: a16z.tenets.minimize-trust
title: "Design so that as little as possible must go right and as few parties as possible must be trusted"
name: "Minimize trust"
plain: The fewer people you have to trust, the fewer ways it can fail.
layer: tenet
grounding: derived
status: proposed
kind: heuristic
provenance: a16z
ref: Tenet 12
applies_when: you design a protocol or a system with many participants
prescribes: remove trusted parties where you can, prefer the weakest trust assumption such as one honest participant, and make participation cheap enough that many can take part
evidence: none
because: [foundation.survival]
uses: []
axes: []
routes: []
claims:
falsifier: Protocols that assume an honest majority fail no more often than protocols that need one honest participant.
created: 2026-10-19
---

A system that survives if just one participant is honest has a smaller set of ruinous failures than one that needs most to be honest. Fewer trusted parties is the survival principle applied to protocol design. Draft: my derivation, not yet reviewed.
