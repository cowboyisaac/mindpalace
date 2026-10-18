# mindpalace

A workbench for turning principles into small, composable records ("mind gems"), auditing them for coherence, and eventually keeping a calibrated record of my own decisions.

First corpus: Ray Dalio's *Principles*, treated as hypotheses to test, not rules to adopt.

## A gem

One claim per markdown file, with front matter. Nothing is a database; every view is a scan.

Real example (`gems/dalio/work/5.2.b.md`, abridged; `title`, `provenance` and `created` omitted):

```yaml
id: dalio.work.5.2.b          # source.part.number, matches the path under gems/
status: proposed              # proposed | accepted | superseded
kind: empirical-claim         # invariant | heuristic | procedure | empirical-claim | definition | value
level: sub                    # top | mid | sub (the source's outline levels)
ref: Work 5.2.b
page: 263                     # pdf page of the quote
quote: "<=25 words from the source"
part_of: dalio.work.5.2       # the source's outline, mechanical
because: []                   # reasons the source states
uses: []                      # terms or rules this gem relies on
applies_when: ...             # the condition
prescribes: ...               # the action
axes: [credentials-vs-reasoning:credentials, credentials-vs-reasoning:reasoning]   # variable and direction, from gems/axes.txt
routes: [credentials-vs-reasoning]             # states an explicit rule for choosing between poles
evidence: none                # none | analogy | anecdote | asserted-observation | data
claims:                       # empirical claims hidden in the prescription
  - ...
falsifier:                    # what would show it wrong; empty is flagged
```

Why this shape: a contradiction can only be detected mechanically between structured claims (a condition, a prescription, a direction on an axis), so the schema is the audit tool. `part_of` (the author's outline) is kept apart from `because` and `uses` (logic), since whether a sub-principle follows from its parent is itself an audit question.

## Tools

Stdlib Python 3. From the repo root:

```
python3 tools/gems.py check [--source sources/principles.txt]   # structure, cycles, quotes and pages vs source
python3 tools/gems.py tensions    # per axis: gems on each pole, and which gems state a routing rule
python3 tools/gems.py roots       # foundations ranked by transitive dependents
python3 tools/gems.py deps ID     # transitive dependents of a gem
python3 tools/gems.py gaps        # missing falsifiers, evidence mix
python3 tools/gems.py summary     # compact one line per gem
python3 tools/gems.py context     # gem-only rule set for divergence tests
python3 tests/test_gems.py
```

## Audit method

1. **Structural** (deterministic): cycles, foundations by blast radius, axes with opposing gems, missing falsifiers.
2. **Semantic** (model, narrow questions, independent passes): overlapping conditions with incompatible prescriptions, plus the author's strongest reply.
3. **Behavioral**: write fence-case scenarios, have independent judges decide using only the rule text, and record where they diverge or must step outside the rules.
4. **Human**: every finding is checked against the source text before it is trusted.

Findings live in `audits/<scope>/findings/` and carry a class, a confidence, the author's steelman, and a candidate routing rule. Classes: contradiction, unrouted-tension, unfalsifiable, circular, scope-mismatch, unverified-claim, routed.

## Source handling

`sources/` is gitignored. To reproduce, supply the book as a PDF and run `pdftotext -layout principles.pdf sources/principles.txt`. Gems hold paraphrases, a short quote and a page number, never the book's text.

## Status

Pilot: Dalio, Work Principles chapter 5 (29 gems, 6 open findings, 6 divergence runs). See `audits/work-5/REPORT.md`.
