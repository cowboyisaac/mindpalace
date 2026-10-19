# mindpalace

A workbench for turning principles into small, composable records ("mind gems"), auditing them for coherence, and eventually keeping a calibrated record of my own decisions.

First corpus: Ray Dalio's *Principles*, treated as hypotheses to test, not rules to adopt.

## Layers and schools

The palace has three layers. Only the first is shared; everything else belongs to one school (one mind or one book).

1. **Universal roots** (`gems/universal/`): what holds for any reasoner. Today: Bayesian updating of beliefs, and decision under uncertainty. Each carries a falsifier and extended readings (Cox, Dutch book, von Neumann-Morgenstern, value of information) instead of quotes.
2. **Core principles of a school** (`gems/<school>/core/`): a handful (about 10) that explain the school's many rules, each derived from a universal root.
3. **The school's own rules** (`gems/<school>/...`): the source's principles, quoted and paged, as in the Dalio pilot.

Rules enforced by `check`: a universal gem may not rely on any school; a school gem may rely only on its own school and the universal roots (so two schools meet only through the roots); every school is listed in `gems/schools.txt`. Each school has its own `axes.txt` (its tensions) and, optionally, an `outline/<school>.txt` plus `gems/<school>/placement.txt`, which assigns each of the book's top and mid-level principles to a core. Placement is made by three independent judges and merged by majority (`tools/outline.py place`); the raw votes are in `audits/distillation/judges/`. `python3 tools/gems.py coverage` reports how much of a book its cores explain.

To add a mind: create `gems/<id>/`, add a line to `gems/schools.txt`, write its cores with `because: [universal.bayes, ...]`, then its rules.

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

A clash is authored once, on either gem, as `opposes:` followed by `- <gem id>: <why they clash>`. The checker requires the two gems to sit on opposite poles of a shared axis, so a clash cannot be asserted without saying which tension it concerns. Axes live in `gems/axes.txt` as `name: pole | pole :: the plain question a reader is asking`.

Why this shape: a contradiction can only be detected mechanically between structured claims (a condition, a prescription, a direction on an axis), so the schema is the audit tool. `part_of` (the author's outline) is kept apart from `because` and `uses` (logic), since whether a sub-principle follows from its parent is itself an audit question.

## Tools

Stdlib Python 3. From the repo root:

```
python3 tools/gems.py check [--source sources/principles.txt]   # structure, cycles, quotes and pages vs source
python3 tools/gems.py tensions    # per axis: gems on each pole, and which gems state a routing rule
python3 tools/gems.py clashes     # authored clashes between specific gems, with the reason
python3 tools/gems.py coverage    # how much of a book its core principles explain
python3 tools/outline.py show --source sources/principles.txt --levels top,mid   # the book's outline
python3 tools/gems.py roots       # foundations ranked by transitive dependents
python3 tools/gems.py deps ID     # transitive dependents of a gem
python3 tools/gems.py gaps        # missing falsifiers, evidence mix
python3 tools/gems.py summary     # compact one line per gem
python3 tools/gems.py context     # gem-only rule set for divergence tests
python3 tests/test_gems.py && python3 tests/test_explorer.py
```

## Explorer

```
python3 mind_palace_explorer/server.py --open      # http://127.0.0.1:8765
```

A local, read-only browser for the gems. Stdlib server, no build step, no external libraries. It re-reads the markdown whenever a file changes, so edit a gem and watch the map update. Everything is shown as claims, quotes and clashes in plain words, never as bare IDs.

- **Tensions**: each tension as the question it answers ("Whose view should win: the person with the track record, or the person with the better argument?"), then every specific clash with both source quotes side by side and why they conflict, then what the text offers to decide between them, then what the audit found.
- **Map**: force-directed; dot size is how many gems rely on it. Select a gem to see its clashes in bold, or light up what relies on it (what breaks if it is wrong). **Focus on one tension** shows only that tension's gems in two columns, one side against the other, with the clashes drawn between them. Click a red line to open that clash.
- **Outline**: the source's own structure, flagging only exceptions: clashes, findings, and the few gems that say what would prove them wrong.
- **Findings**: each opens with the claim in plain language, then the gems involved, the evidence, the author's strongest reply and a candidate fix. "Show these gems in the map" lights up exactly those gems.
- Search with `/`, filter by kind, by "can't be proven wrong" or by findings. State is kept in the URL hash, so views can be bookmarked. References to gems not yet written show as dashed pending dots.

## Audit method

1. **Structural** (deterministic): cycles, foundations by blast radius, axes with opposing gems, missing falsifiers.
2. **Semantic** (model, narrow questions, independent passes): overlapping conditions with incompatible prescriptions, plus the author's strongest reply.
3. **Behavioral**: write fence-case scenarios, have independent judges decide using only the rule text, and record where they diverge or must step outside the rules.
4. **Human**: every finding is checked against the source text before it is trusted.

Findings live in `audits/<scope>/findings/` and carry a class, a confidence, the author's steelman, and a candidate routing rule. Classes: contradiction, unrouted-tension, unfalsifiable, circular, scope-mismatch, unverified-claim, routed.

## Source handling

`sources/` is gitignored. To reproduce, supply the book as a PDF and run `pdftotext -layout principles.pdf sources/principles.txt`. Gems hold paraphrases, a short quote and a page number, never the book's text.

## Status

Pilot: Dalio, Work Principles chapter 5 (29 gems, 12 authored clashes, 6 open findings, 6 divergence runs). See `audits/work-5/REPORT.md`.
