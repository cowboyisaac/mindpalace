---
id: foundation.decision
title: "Act on the option with the best expected value by your own values, and gather more information only while it is worth its cost"
name: "Expected value"
plain: Pick the option that works out best on average for what you actually care about, and don't pay more to find out than the answer is worth.
layer: foundation
status: proposed
kind: invariant
provenance: mine
ref: Expected value
applies_when: you must choose between actions whose outcomes are uncertain
prescribes: weigh each option by the probability and value of its outcomes, including later effects; keep investigating only while the expected gain from knowing more exceeds the cost of waiting
evidence: proof
because: [foundation.bayes]
uses: []
axes: []
routes: []
readings:
  - von Neumann and Morgenstern: expected-utility theorem
  - Savage, The Foundations of Statistics: subjective expected utility
  - Howard, Information Value Theory: the value of information
claims:
falsifier: A decision rule that, under the same beliefs and values, reliably does better than expected-value maximization over repeated decisions.
assumes:
  - The decider's preferences over outcomes are complete and consistent
  - Probabilities of outcomes are available or can be estimated
  - The decision is made once, or its repetition is accounted for
undercutters:
  - Evidence that the decider cannot estimate probabilities in this domain (deep uncertainty)
  - Evidence that the decider's values change in the course of the decision
created: 2026-10-19
---

The root of the action side. Probabilities come from the Bayesian root; the values being maximized are a free parameter that each school supplies. The readings are cited from memory and not yet checked.

On its own this is incomplete for repeated bets that can end in ruin; the constraint that completes it is foundation.survival.
