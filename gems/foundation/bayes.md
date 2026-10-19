---
id: foundation.bayes
title: "Hold beliefs as degrees of confidence and update them by how diagnostic the evidence is"
name: "Bayesian"
plain: Be as sure as the evidence deserves, and change your mind exactly as much as new evidence demands.
layer: foundation
status: proposed
kind: invariant
provenance: mine
ref: Bayesian
applies_when: you must form or revise a belief under uncertainty
prescribes: keep a calibrated degree of confidence in each claim; when evidence arrives, shift it in proportion to how much more likely that evidence is if the claim is true than if it is false; weigh a report by the reliability of its source
evidence: proof
because: []
uses: []
axes: []
routes: []
readings:
  - Cox's theorem: any consistent system of plausible reasoning is equivalent to probability theory
  - Dutch book arguments (Ramsey, de Finetti): incoherent degrees of belief guarantee a sure loss
  - Jaynes, Probability Theory: The Logic of Science
support:
  - In a classic study about 95 of 100 physicians, told that a cancer screen had a 1% base rate, 80% sensitivity and a 9.6% false-positive rate, estimated the chance of cancer after a positive result at about 75%. The correct answer is about 8%. :: Gerd Gigerenzer, 'Helping Physicians Understand Screening Tests Will Improve Health Care', APS Observer (psychologicalscience.org), describing Eddy (1982). Secondhand account of Eddy's informal study; the correct answer is 7.7 to 7.8% depending on rounding. Page not opened.
claims:
falsifier: A rival way of updating beliefs that, given the same information, makes better-calibrated predictions than Bayesian updating on resolved questions, out of sample.
assumes:
  - Beliefs can be represented by numbers between 0 and 1 that obey the rules of probability
  - The hypotheses being compared include the true one, or a catch-all is kept
  - Likelihoods of the evidence under each hypothesis can be estimated well enough to be useful
undercutters:
  - Evidence that likelihoods in this domain cannot be estimated (the reference class is unstable)
  - Evidence that the person updating assigns likelihoods in a systematically biased way
created: 2026-10-19
---

The root of the epistemic side. Everything about evidence, source reliability, calibration and disagreement derives from it. The readings are cited from memory and not yet checked.
