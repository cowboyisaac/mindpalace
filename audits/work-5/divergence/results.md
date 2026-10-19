# Divergence test: Work 5 (pilot)

> Note (2026-10-19): the scenarios stipulate facts and the judges saw only the gems, so these runs measure the test design, not Dalio. Kept as a record of the experiment; do not cite the results. See `audits/work-5/REPORT.md`.

Question: do the 29 gems determine a decision in two fence cases? Three independent runs per scenario. Each run saw only `python3 tools/gems.py context` (rule text, no source notes, no findings) and one scenario file, and did not see the other runs. Run 2026-10-18. Replies condensed below; the tag OUTSIDE is the judges' own marker for a step the rules did not supply.

| Run | Decision | Settled by | OUTSIDE step | Confidence rules determine it | Nearest alternative |
|---|---|---|---|---|---|
| A1 | A: choose X, seniors probe junior, skip 4-week test | 5, 5.5.d | cost of the test vs the timeline | 0.55 | C via 5.2.c |
| A2 | D: X by default, bounded stress test by seniors | 5, 5.5.d | cost of a stress test | 0.50 | A via 5.5.d, 5.3.b; C via 5.2.c |
| A3 | A: choose X, seniors question the junior's argument | 5, 5.5.d | cost of the 4-week test | 0.55 | C via 5.2.c, 5.5.a |
| B1 | A: buy at 3% plus a short stress test | 5.5.d | time-boxing the stress test | 0.70 | C via 5.5.a, 5.2.c |
| B2 | A: buy at 3% plus a fast stress test | 5.5.d | whether a stress test can be time-boxed | 0.70 | C via 5.5.a, 5.2.c |
| B3 | A: buy at 3% plus a short stress test | 5.5.d | limiting debate to a few days | 0.60 | C via 5.5.a, 5.2.c |

## What the runs show

1. **The direction converged.** 5 of 6 runs chose A, and the sixth chose a variant of A. Every run named C (test or debate until resolved) as the nearest alternative, supported by 5.2.c and 5.5.a.
2. **Proportionality was not decided by the rules.** 6 of 6 runs used an OUTSIDE judgment on how much to test or debate, and 6 of 6 listed cost, time pressure or reversibility as something the rules are silent on.
3. **The reasoning criterion of 5.2.b did not operate.** All three A runs called the junior "not believable" under 5.2.b, although the junior's argument was stated to be logically coherent (a coherent causal explanation is criterion 2 and would make the junior "somewhat believable"). In every A run the senior engineers' probing replaced the stress test that 5.2.c asks for.
4. **Mean stated confidence was 0.6**, range 0.50 to 0.70.

## Limits

- n = 3 per scenario. This is a smoke test, not a measurement.
- The judges are a model that may know the source; stripping names reduces but does not remove that.
- Scenario B states that the CIO cannot say precisely what the seniors get wrong, which triggers 5.5.d by construction. Convergence there is partly built in.
- Convergence on A may reflect shared model priors, not the rules.
