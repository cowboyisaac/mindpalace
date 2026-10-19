---
id: foundation.survival
title: "Fix the worst loss you can survive, then choose the best expected value within it"
name: "Survival first"
plain: "Never bet more than you can afford to lose, however good the odds look."
layer: foundation
status: proposed
kind: invariant
provenance: mine
ref: Survival first
applies_when: you are sizing a bet, taking on debt, or choosing among options that carry a small chance of a very large loss
prescribes: first set the largest loss you could absorb without being knocked out of the game, discard options whose worst case exceeds it, and only then choose the best expected value among the rest; size repeated bets so that no single outcome can end the sequence
evidence: proof
because: [foundation.decision]
uses: []
axes: []
routes: []
readings:
  - Kelly (1956), A New Interpretation of Information Rate: for repeated bets that compound, the growth-maximizing stake is a fraction of capital, and betting more than that lowers long-run growth and can lead to ruin
  - Roy (1952), Safety First and the Holding of Assets: choose by first limiting the probability of a disaster
  - Peters (2019), The ergodicity problem in economics: for multiplicative, repeated bets, the average over many parallel players differs from what one player experiences over time
  - Rockafellar and Uryasev (2000), Optimization of conditional value-at-risk: a standard way to limit the size of the worst tail, not only its probability
support:
  - In September 1998 fourteen banks and brokerages, convened by the New York Fed, put about $3.6 billion into the hedge fund Long-Term Capital Management, which had carried roughly $30 of debt for each $1 of its own capital. No public money was used. :: Federal Reserve History, 'Near Failure of Long-Term Capital Management' (federalreservehistory.org/essays/ltcm-near-failure). The exact amount is $3.625 billion in other sources and the leverage ratio is 25 to 30 to 1 depending on source and date. Checked from search listings; the page itself was not opened.
claims:
falsifier: Strategies that accept a real chance of ruin for a higher average payoff outperform capped-exposure strategies over lifetimes of repeated decisions, once the ruin cases are counted.
assumes:
  - Bets compound multiplicatively, so a large loss shrinks every later stake
  - A wipeout is irreversible and ends the sequence of bets
  - The worst case can be estimated well enough to set the limit
undercutters:
  - Evidence that a rescue is reliably available, so that ruin is recoverable
  - Domains where outcomes add rather than multiply, so the average and the lived path agree
created: 2026-10-19
---

Draft: my reasoning, not yet reviewed. Decision theory says to maximize expected value by your own values. Applied to money, one bet at a time, that can mislead: the average across many parallel players is not what one player experiences when the same player must keep playing, because a wipeout removes every later bet. So the objective needs a constraint beside it. How large a loss you accept is itself a value, so the limit is yours to set. That a limit should exist, and should come before the optimizing, is what the mathematics supports. Buffett's "never risk what you cannot afford to lose" and Berkshire's avoid-ruin tenet are this principle applied to investing. Dalio's expected-value principle (Life 5.6) does not carry the constraint; his p.51 story states it, see finding dalio.F7.
