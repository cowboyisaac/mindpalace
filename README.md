# mindpalace

A workbench for turning principles into small, composable records ("mind gems"), auditing them for coherence, and eventually keeping a calibrated record of my own decisions.

First corpus: Ray Dalio's *Principles*, treated as hypotheses to test, not rules to adopt.

## The fast loop (no model calls)

Everything that used to need an agent or a long read is a script over a local full-text index (SQLite FTS5, in the gitignored `.cache/`; it refreshes itself when a text or gem changes).

```
python3 tools/ingest.py URL_OR_FILE --school ID --name SLUG   # fetch/convert a page, PDF or text into sources/ID/ and index it
python3 tools/search.py "words"            [--school ID] [--kind source|gem]   # ranked passages and gems ("do we already have this?")
python3 tools/search.py --quote "loose paraphrase" --school ID                 # exact verbatim spans (25 words or fewer), verified
python3 tools/addrule.py --school ID --tenet SLUG --find "words" --ref ... --where ... --title ... --when ... --do ...   # write a rule from a found quote
sh tools/verify.sh                         # structure, quotes and every test in one go
```

A new school then takes minutes: `new_school.py`, a few `ingest.py` calls, tenets by hand, rules with `addrule.py`, `verify.sh`. The explorer's **Search texts** tab does the same searches in the browser.

## Three voices, kept apart

Every piece of text in the palace is in exactly one voice, shown by a badge in the explorer, so it is always clear what the author said and what I added.

| Voice | What it is | Where |
|---|---|---|
| **Author's words** | A quotation (25 words or fewer) with a page or pointer, checked against the source | a school's `rules/` |
| **My reading** | My distillation of what explains the school: its tenets, the plain-language lines, the reasons two passages clash. The author did not state these in this form | a school's `tenets/`, the `opposes:` reasons |
| **My own** | My foundation principles, my audit findings, and my **suggested improvements** (each marked "mine, not the author's") | `gems/foundation/`, `audits/` |

A finding separates its parts: the evidence (the author's words with pages and what I checked), the author's likely reply (my steelman, to be confirmed with them), and the suggested improvement. `python3 tools/letter.py <school>` assembles these from the files into a draft letter to the author, with the author's words, our reading, our questions and our suggestions in separate labelled blocks. It writes no prose of its own and is a draft to check before sending.

## Rigor built in

The palace holds itself to the standards it records. All of this is checked by `gems.py check`, not by convention.

| Idea | What is built |
|---|---|
| Progress, not just patches (Lakatos) | `tools/ledger.py`: predictions with a probability and the principles used, written before the outcome, resolved once, then scored (Brier, calibration). `ledger.py progress` compares each school's right calls with the findings patched, and gives no verdict below 10 resolved predictions. |
| What a test assumes (Duhem-Quine, defeaters) | `assumes:` and `undercutters:` beside `falsifier:`. |
| Credence moves only on evidence (Bayes) | `credence_log:` entries `date | p | basis`, added with `tools/annotate.py credence`. |
| Accepted means reviewed (Gettier) | `status: accepted` needs a credence entry, a `reopen_if:` (the evidence that would reopen it) and a `checked_by:` entry from someone other than the drafter (`annotate.py check`). `gems.py unchecked` lists what is still a draft. |
| Contact with the world (coherentism's isolation problem) | A tenet with no rule or quote under it is flagged. |
| How principles improve (reflective equilibrium) | `revises:` on the replacing gem (`gem :: principle|judgment :: reason`); a gem marked superseded must be revised by another. `gems.py history` lists them. |
| Whose words (testimony) | Every rule declares `source_kind`: primary, transcript or secondary. |

## Relatable and academic

Each foundation principle and tenet has a one-line plain statement (`plain:`) a non-expert can repeat ("Never bet more than you can afford to lose"), and a collapsible list of facts and quotes behind it (`support:` items written `claim :: source`; a tenet also shows the quotes of the rules under it). Facts are only added with a source, and the source line says how far it was checked.

## The three layers

Every gem lives in exactly one layer, and its folder says which. Dependencies only point downward.

| Layer | Name | Folder | What it is |
|---|---|---|---|
| 1 | **Foundation** | `gems/foundation/` | **My own** meta principles. They hold for any reasoner, so every school may rest on them. Today nine. Three to start: Bayesian, Expected value, and Survival first (fix the worst loss you can survive, then maximize expected value inside it). Six drafted from the epistemology school: Hear the other side, Suspect your favorites, Research programmes, Test by refutation, Trust testimony, Keep alternatives alive. Each carries a falsifier; the first three carry extended readings (Cox, Dutch book, von Neumann-Morgenstern, value of information) and the six list the author rules that rest on them. |
| 2 | **Tenets** | `gems/<school>/tenets/` | A school's own meta principles: the dozen or so ideas that explain its many rules (Dalio has ten). A tenet is either `grounding: derived` (it rests on my foundation, and says why) or `grounding: native` (the school's own commitment, not derivable from mine, and it says why not). |
| 3 | **Rules** | `gems/<school>/rules/` | The school's concrete principles, as written in its source: paraphrase, a short quote, a page. Each rests on a tenet. |

Enforced by `check`: a foundation principle relies on nothing outside the foundation; a school relies only on itself and the foundation (two schools meet only through the foundation); a tenet may not rest on a rule; a gem's declared `layer` must match its folder; a derived tenet must cite a foundation principle and a native one must not; every school is listed in `gems/schools.txt`.

Each school also has its own `axes.txt` (the tensions inside it), an `outline/<school>.txt`, and `gems/<school>/placement.txt`, which assigns each of the book's top and mid-level principles to a tenet. Placement is made by three independent judges and merged by majority (`tools/outline.py place`); the raw votes are in `audits/distillation/judges/`. `python3 tools/gems.py coverage` reports how much of a book its tenets explain.

To add a mind (a school): `python3 tools/new_school.py <id> "<Name>" "<what it is>" [--source sources/<id>.txt]` scaffolds `gems/<id>/{tenets,rules}`, a tension list, and its line in `gems/schools.txt`. Then write its tenets (derived ones with `because: [foundation....]`, native ones with a note on why they are not derivable) and its rules (a short quote, a `where` pointer or page, `because: [<id>.tenets....]`). A school with a local source text gets every quote checked against it. The browser picks the new school up automatically.

Schools so far (counts from `gems.py usage`): `dalio` (Ray Dalio, *Principles*; 10 tenets, 29 rules written, 160 book principles placed), `berkshire` (Buffett and Munger; 11 tenets, 49 rules from the Owner's Manual, letters and talks), `epistemology` (9 tenets, 63 rules from classic essays and Stanford Encyclopedia entries; 30 of those rules rest directly on the foundation: on the six principles drafted from this school and on Bayesian), and `a16z` (Andreessen and Horowitz's public essays and a16z crypto researchers; 12 tenets, 41 rules; the two Horowitz books need your copies: `python3 tools/ingest.py book.pdf --school a16z --name hard-thing`). Every tenet and derivation is a first draft.

## A gem

One claim per markdown file, with front matter. Nothing is a database; every view is a scan.

Real example (`gems/dalio/rules/work/5.2.b.md`, abridged; `title`, `provenance` and `created` omitted):

```yaml
id: dalio.rules.work.5.2.b          # matches the path under gems/ (school.layer.part.number)
status: proposed              # proposed | accepted | superseded
kind: empirical-claim         # invariant | heuristic | procedure | empirical-claim | definition | value
level: sub                    # top | mid | sub (the source's outline levels)
ref: Work 5.2.b
page: 263                     # pdf page of the quote
quote: "<=25 words from the source"
part_of: dalio.rules.work.5.2       # the source's outline, mechanical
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
python3 tools/gems.py check       # structure, cycles, layers; quotes and pages vs each school's own source
python3 tools/gems.py tensions    # per axis: gems on each pole, and which gems state a routing rule
python3 tools/gems.py clashes     # authored clashes between specific gems, with the reason
python3 tools/gems.py coverage    # how much of a book its tenets explain
python3 tools/gems.py usage       # which tenets of which school rest on each foundation principle
python3 tools/letter.py SCHOOL    # draft notes to the author: their words, our reading, our suggestions
python3 tools/outline.py show --source sources/principles.txt --levels top,mid   # a book's outline
python3 tools/new_school.py ID "Name" "About"   # scaffold a new school
python3 tools/gems.py roots       # foundations ranked by transitive dependents
python3 tools/gems.py deps ID     # transitive dependents of a gem
python3 tools/gems.py gaps        # missing falsifiers, evidence mix
python3 tools/gems.py summary     # compact one line per gem
python3 tools/gems.py context     # gem-only rule set for divergence tests
sh tools/verify.sh
```

## Explorer

```
python3 mind_palace_explorer/server.py --open      # http://127.0.0.1:8765
```

A local, read-only browser. Stdlib server, no build step, no external libraries; it re-reads the markdown whenever a file changes.

**Where you are is always visible.** The top row has one tab per world: **Me** (your foundation), then one tab per school, then **+ Add a school**. A coloured bar says which you are in, and for a school it shows the path *1 My principles > 2 tenets > 3 rules*, each step clickable, so a school's tenets always point back to the principles of yours they rest on.

- **Me / My principles**: each principle is one collapsed row with a summary of which schools use it and how many tenets. Click to see why it holds, what would prove it wrong, and the tenets that rest on it; click a school name to go there.
- **School / Tenets**: one collapsed row per tenet showing which of your principles it rests on (or "native"). Expand for the reasoning and the rules that follow from it.
- **School / Rules**: the school's own principles with the author's words, grouped under tenets (or the book's own outline where it has one).
- **School / Tensions and Findings**: each tension as the question it answers, with both quotes side by side and why they clash, and the audit findings.
- **Map**: force-directed, scoped to where you are. Select a gem to see its clashes, or light up what relies on it. "Focus on one tension" lays the two sides out in columns.

Search with `/`. State is kept in the URL hash, so views can be bookmarked.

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
