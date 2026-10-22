# mindpalace

A workbench for turning other people's principles into small, checkable records ("gems"), auditing them against each other and against a foundation of my own, and keeping a calibrated record of my own decisions.

First corpus: Ray Dalio's *Principles*, treated as hypotheses to test, not rules to adopt. It now also holds Berkshire Hathaway (Buffett and Munger), a16z (Andreessen and Horowitz), Stoicism (Epictetus, Marcus Aurelius, Seneca and others, in public-domain translation), Naval Ravikant, Jeff Bezos and Nassim Taleb. Epistemology is not one of the schools: it is the method the whole palace is held to (see below).

**Contents:** [Why](#why-this-exists) · [Epistemology is the method](#epistemology-is-the-method) · [The structure at a glance](#the-structure-at-a-glance) · [One chain, end to end](#one-chain-end-to-end) · [Concepts](#the-concepts-in-one-table) · [How the pieces fit](#how-the-pieces-fit) · [Try it](#try-it) · [Reference](#three-voices-kept-apart)

## Why this exists

Books of principles are collections of confident claims. Taken whole they overwhelm (Dalio's outline alone has 160 placed principles), they pull in different directions and rarely say how to weigh them, two authors cannot be compared because they share no vocabulary, and it is easy to blur what the author said with what I think they meant. Each problem has a matching piece of the design:

| Problem | What the palace does about it |
|---|---|
| Too many principles to hold in your head | **Tenets**: the dozen or so ideas that explain a school's many rules, so you can learn a school from ten sentences and drill down only when needed. |
| Authors cannot be compared directly | A **foundation** of my own meta principles. Every school is read against it and schools meet only through it, so "Dalio vs Buffett" becomes "how does each relate to the same ground". |
| Tensions are buried in prose | Each claim is a small structured record (a condition, a prescription, the named tension it sits on), so the tensions between claims can be listed and checked. Whether two claims really clash is a judgment: it is tested against the source by a reader who did not write the claim, never decided by a script. |
| Claims that can never be wrong | Every empirical claim says what would prove it wrong (`falsifier:`) and what that test assumes. Claims with no falsifier are flagged, not hidden. |
| Mixing the author's words with my interpretation | **Three voices**, kept apart and badged everywhere: the author's words (a checked quote and a page), my reading, and my own. Anything stated as the author's is a verified quotation, so I can write to the authors with confidence. |
| Principles that feel right but do not help me decide | A **ledger** of my own predictions with probabilities, written before the outcome and scored afterwards, so I learn which principles actually earn their keep. |

The aim is not to crown a winner. It is to make each school's claims small enough to test, honest about whose they are, and comparable on common ground. Everything in the palace is a draft until a second person has checked it.

## Epistemology is the method

The palace is applied epistemology. Epistemology asks what counts as knowing and how to earn it, and the palace holds its own gems to those standards. That is why thirteen of the fifteen foundation principles are about how to know (the other two, Expected value and Survival first, are about how to act), and why each criterion in the gem rubric (`tools/rubric.json`) names the principle it rests on, or says it is only a convention. A good gem is not a matter of taste: it is one that meets the standards of knowing.

| A good gem or a sound process... | ...applies this principle | Where it shows up |
|---|---|---|
| says what would prove it wrong | Test by refutation | `falsifier:`, the `has-falsifier` check |
| is one claim, and says what its test assumes | Keep alternatives alive | `one-claim`, `assumes:`, `undercutters:` |
| backs its evidence level; moves credence only on evidence | Bayesian, Evidence duty | `evidence-backed`, `credence_log:` |
| uses the author's words only if checked, and says whose they are | Trust testimony, Checkable method | quote checker, `source_kind:` |
| states a condition and an action, in plain words with a crisp name | Pragmatic meaning | `condition-and-action`, `crisp-name`, `plain:` |
| has a quote that really supports the claim | Knowledge, not luck | `quote-supports-claim` |
| sits under the right tenet; logs how principles change | Reflective equilibrium | placement, `revises:` |
| is read by someone other than its drafter | Hear both sides | the Review queue |
| treats its own drafts, and a rising lint pass rate, with suspicion | Suspect your favorites | the Goodhart guard in `rubric.py report` |
| is tested against outcomes before it is trusted | Research programmes | the ledger, `rubric.py report` |

In Lakatos's terms the foundation is the hard core, and the rubric, lint and authoring skill are the protective belt around it, which can change when evidence says so. Progress is judged by the review loop and the ledger. The mapping above is my reading and a draft for the owner to review.

Two honest limits. Epistemology does not tell us facts about the universe; it tells us how to earn belief about them, and the empirical part is the outcomes the ledger records. And the palace takes a side on a live dispute without saying so: its layering (foundation, then tenets, then rules) is foundationalist, with the "contact with the world" check as the answer to coherentism's isolation objection. Positions the foundation does not settle (foundations vs coherence, the will to believe, paradigm change) are not modelled.

## The structure at a glance

Every gem lives in exactly one of three layers, and its folder says which. Each layer rests on the one below it and never on the one above.

```
  RULES       gems/<school>/rules/     The author's own principles: a paraphrase,
  (many)                               a short quote, a page.
              voice: author's words, checked against the source
                 |  rest on
  TENETS      gems/<school>/tenets/    The dozen or so ideas that explain a school's
  (~10 each)                           rules. Derived from the foundation, or native.
              voice: my reading (drafts for review)
                 |  rest on
  FOUNDATION  gems/foundation/         My own meta principles, true for any reasoner:
  (15 today)                           Bayesian, Expected value, Survival first, ...
              voice: my own
```

- **Schools** (`dalio`, `berkshire`, `a16z`, `stoicism`, `naval`, `bezos`, `taleb`) are the minds being studied. Each has its own tenets and rules and relies only on itself and the foundation. Two schools never reference each other directly; they connect only through a foundation principle both rest on.
- **The foundation is the owner's.** It is where I state what I hold independent of any author. A principle belongs there when it holds for any reasoner. A contested position stays inside the school that holds it, because the foundation should not pretend a live dispute is settled.
- **A tenet is either derived or native.** Derived means it rests on a foundation principle and says why. Native means it is the school's own commitment, not derivable from mine, and it says why not. The count of native tenets is a map of where a school genuinely differs from my foundation.

## One chain, end to end

A real path from the bottom layer to an author's words:

| Layer | Name | What it says |
|---|---|---|
| Foundation | **Survival first** | Never bet more than you can afford to lose, however good the odds look. Formally: fix the worst loss you can survive, then choose the best expected value within it. |
| Berkshire tenet (derived, my reading) | **Avoid ruin** | Never use debt or take risks that could wipe you out, because one zero erases every win before it. |
| Berkshire rule (author's words) | Buffett, 2010 letter | "History tells us that leverage all too often produces zeroes, even when it is employed by very smart people." |

Open "Survival first" in the explorer and you see which tenets from which schools rest on it and how many rules rest on those. Open the quote and you see the tenet and the principle above it. If the foundation principle were wrong, everything under it would be shaky, which is why `gems.py roots` ranks principles by how much rests on them.

Tensions work across the same structure. A school's questions are named as an **axis** (for example `empower-vs-command`), a clash or tension between two gems must say which axis it concerns, and a gem can say it states a rule for choosing between the poles. The explorer's Tensions tab shows each axis as what the passages say to do and when. `gems.py tensions` lists the same structure from the command line.

## The concepts in one table

| Concept | What it is | Where it lives |
|---|---|---|
| **Gem** | One claim in one markdown file with front matter. Nothing is a database; every view is a scan. | `gems/**` |
| **Foundation principle** | One of my own meta principles. Has a crisp `name:` ("Bayesian"), a one-line `plain:` statement, a formal title, a falsifier, and sources for its supporting facts. | `gems/foundation/` |
| **Tenet** | A school's meta principle, in my reading. `grounding: derived` (a foundation principle supplies the decision rule; any extra premises are domain facts, stated) or `native` (the core is a value, a classification or a domain strategy the foundation lacks; the note starts with the closest foundation principle and what is left over). | `gems/<school>/tenets/` |
| **Rule** | The school's own concrete principle: paraphrase, quote of 25 words or fewer, page or pointer, and a `source_kind` (primary, transcript or secondary). | `gems/<school>/rules/` |
| **School** | A mind being studied, with its source text (gitignored) and a line in `gems/schools.txt`. | `gems/<school>/` |
| **Axis** | A question several passages answer, written `name: pole \| pole :: the plain question`. The explorer's Tensions tab shows each as its passages: the situation, what to do, and the author's words. Most turn out to be a decision table (each passage wins in its own situation) and are not called a clash or tension unless one is recorded with a concrete case. | `gems/<school>/axes.txt` |
| **Clash** | Two passages that cannot both be followed by one actor. Rare: most apparent clashes turn out to be trade-offs or two halves of one piece of advice. Authored with `opposes:`, and only after the clash test in the authoring skill. | the gem's front matter |
| **Tension** | Two passages that can both be followed but pull different ways and need weighing; the reason says what must be weighed and whether the author routes the choice. Authored with `weighs:`. | the gem's front matter |
| **Falsifier, assumes, undercutters** | What would show a claim wrong; what that test takes for granted; evidence that would defeat the test itself. | the gem's front matter |
| **Evidence level** | none, analogy, anecdote, asserted-observation, data (or proof for the foundation). | `evidence:` |
| **Status and review** | `proposed`, `accepted`, `superseded`. Accepted needs a credence, a reopen condition and a check by someone other than the drafter. Today everything is still a draft. | `status:`, `checked_by:` |
| **Credence log** | A dated, reasoned probability for a gem, only ever with a stated basis. | `credence_log:` |
| **Finding** | An audit result about a school: class (contradiction, unrouted tension, unfalsifiable, circular, scope mismatch, unverified claim, routed), the author's strongest reply, and a suggested improvement. | `audits/<scope>/findings/` |
| **Rubric** | The checklist for a good gem (`tools/rubric.json`): 15 criteria, 9 checked by `gemlint.py` and 6 needing a reader, each with a real good example, an illustrative bad one and the foundation principle it rests on. It is tested against reviewer verdicts and changed only by the owner. | `tools/rubric.json`, `.claude/skills/gem-authoring/` |
| **Doubt** | A line on a gem, `doubt: 0.55 :: why`, saying I am below 70% sure it is right (a derivation, a filing or a tag) and why. The gem stays, visibly marked, and my confidence is scored against your verdict when you review it. | the gem's front matter |
| **Ledger** | My real predictions: probability, how judged, principles used. Scored with Brier and calibration; no verdict below 10 resolved entries. Currently empty. | `tools/ledger.py` |
| **Voice** | Whose words a piece of text is: author's, my reading, or my own. Shown as a badge. | derived from the layer |

## How the pieces fit

**Studying a school**

1. `ingest.py` brings a text into the gitignored `sources/<school>/` and into a local full-text index.
2. `search.py` finds passages and exact quotes. A quote the index returns is verbatim by construction, so it is never typed by hand.
3. I draft the school's tenets from its primary texts and mark them as drafts. Each is derived from the foundation or marked native.
4. `addrule.py` writes rules from found quotes under their tenet.
5. `gems.py check` verifies structure, layers and every quote and page against the source. `verify.sh` runs it with the tests.
6. Audits look for contradictions, unrouted tensions, unfalsifiable and circular claims, and write findings. `letter.py` assembles a draft note to the author from the files, in separate blocks for their words, our reading, our questions and our suggestions.

**Using it to decide**

When I make or consider a real prediction, I log it in the ledger with a probability and the principles I leaned on, before the outcome is known. When it resolves, the entry is scored and never edited. Over time `ledger.py progress` shows which school's principles were right more often than the findings against them were patched, and refuses to say anything until there is enough data.

**What is judged by a person and what by a script**

Scripts answer structure: dependencies, cycles, layers, coverage, usage, gaps. A person (or a model, labelled as a draft) answers meaning: what a principle means, whether a clash is real, which tenet a rule follows from. The palace marks every such judgment as a draft until someone other than the drafter has checked it.

## Try it

```
sh tools/verify.sh                                  # structure, every quote against its source, all tests
python3 mind_palace_explorer/server.py --open       # the browser at http://127.0.0.1:8765
```

In the explorer, start on **Me / My principles** to see the foundation and which schools rest on each principle. Pick a school and walk **1 My principles, 2 tenets, 3 rules**: each step is clickable and points back to what it rests on. **Tensions** shows the questions a school's passages answer in more than one way, with what each says to do and when, and **Search texts** searches the source texts.

The sections below are reference: the three voices, the layers and their enforced rules, the shape of a gem, the rigor built in, the tools, the explorer, and the audit method.

## Three voices, kept apart

Every piece of text in the palace is in exactly one voice, shown by a badge in the explorer, so it is always clear what the author said and what I added.

| Voice | What it is | Where |
|---|---|---|
| **Author's words** | A quotation (25 words or fewer) with a page or pointer, checked against the source | a school's `rules/` |
| **My reading** | My distillation of what explains the school: its tenets, the plain-language lines, the reasons two passages clash or pull apart. The author did not state these in this form | a school's `tenets/`, the `opposes:` and `weighs:` reasons |
| **My own** | My foundation principles, my audit findings, and my **suggested improvements** (each marked "mine, not the author's") | `gems/foundation/`, `audits/` |

A finding separates its parts: the evidence (the author's words with pages and what I checked), the author's likely reply (my steelman, to be confirmed with them), and the suggested improvement. `python3 tools/letter.py <school>` assembles these from the files into a draft letter to the author, with the author's words, our reading, our questions and our suggestions in separate labelled blocks. It writes no prose of its own and is a draft to check before sending.

## The three layers in detail

Every gem lives in exactly one layer, and its folder says which. Dependencies only point downward: rules rest on tenets, tenets rest on the foundation.

| Layer | Name | Folder | What it is |
|---|---|---|---|
| 1 | **Foundation** | `gems/foundation/` | **My own** meta principles. They hold for any reasoner, so every school may rest on them. Today fifteen. Three to start: Bayesian, Expected value, and Survival first (fix the worst loss you can survive, then maximize expected value inside it). Eleven drafted from the epistemology literature (Bacon, Hume, Mill, Clifford, James, Peirce, Popper, Kuhn, Lakatos and encyclopedia entries), on how to know: Test by refutation, Suspect your favorites, Hear both sides, Trust testimony, Keep alternatives alive, Research programmes, Pragmatic meaning, Evidence duty, Checkable method, Reflective equilibrium, Knowledge not luck. One more comes from the owner's own idea, Reality decides (the world's response, weighted by how clear it is, is the judge of a belief or a plan). Each carries a falsifier and what its test assumes; the first three carry extended readings (Cox, Dutch book, von Neumann-Morgenstern, value of information) and the eleven list the works they draw on. |
| 2 | **Tenets** | `gems/<school>/tenets/` | A school's own meta principles: the dozen or so ideas that explain its many rules (Dalio has ten). A tenet is either `grounding: derived` (it rests on my foundation, and says why) or `grounding: native` (the school's own commitment, not derivable from mine, and it says why not). |
| 3 | **Rules** | `gems/<school>/rules/` | The school's concrete principles, as written in its source: paraphrase, a short quote, a page. Each rests on a tenet. |

Enforced by `check`: a foundation principle relies on nothing outside the foundation; a school relies only on itself and the foundation (two schools meet only through the foundation); a tenet may not rest on a rule; a gem's declared `layer` must match its folder; a derived tenet must cite a foundation principle and a native one must not; every school is listed in `gems/schools.txt`.

Each school also has its own `axes.txt` (the tensions inside it), an `outline/<school>.txt`, and `gems/<school>/placement.txt`, which assigns each of the book's top and mid-level principles to a tenet. Placement is made by three independent judges and merged by majority (`tools/outline.py place`); the raw votes are in `audits/distillation/judges/`. `python3 tools/gems.py coverage` reports how much of a book its tenets explain.

To add a mind (a school): `python3 tools/new_school.py <id> "<Name>" "<what it is>" [--source sources/<id>.txt]` scaffolds `gems/<id>/{tenets,rules}`, a tension list, and its line in `gems/schools.txt`. Then write its tenets (derived ones with `because: [foundation....]`, native ones with a note on why they are not derivable) and its rules (a short quote, a `where` pointer or page, `because: [<id>.tenets....]`). A school with a local source text gets every quote checked against it. The browser picks the new school up automatically.

Schools so far (counts from `gems.py usage`): `dalio` (Ray Dalio, *Principles*; 10 tenets, 29 rules written, 160 book principles placed), `berkshire` (Buffett and Munger; 11 tenets, 49 rules from the Owner's Manual, letters and talks), `a16z` (Andreessen and Horowitz's public essays on startups, management and building; 9 tenets, 30 rules; general principles only, nothing specific to a technology such as blockchains or zero-knowledge proofs; the two Horowitz books need your copies: `python3 tools/ingest.py book.pdf --school a16z --name hard-thing`), and `stoicism` (Epictetus, Marcus Aurelius, Seneca, Musonius Rufus and Hierocles in public-domain translation, plus later accounts of the early Stoics by Diogenes Laertius and Cicero marked as secondary; 10 tenets, 3 derived and 7 native, 49 rules, one recorded tension; Atomic Habits would need your copy), and `naval` (Naval Ravikant's own site, an edited Tim Ferriss transcript, his 2008 notes and the free Almanack compilation, mostly marked transcript because they are edited conversations; 10 tenets, 5 derived and 5 native, 30 rules, no recorded tension; general principles only), `bezos` (the Amazon shareholder letters, 1997 to 2020, his own writing; 10 tenets, 6 derived and 4 native, 31 rules, no recorded tension; business-line content left out), and `taleb` (his freely published papers and essays only, with the co-authored precautionary paper marked secondary; 8 tenets, 5 derived and 3 native, 32 rules, no recorded tension; his five main books would need your copies: `python3 tools/ingest.py book.pdf --school taleb --name SLUG`). Every tenet and derivation is a first draft.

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
axes: [credentials-vs-reasoning:credentials, credentials-vs-reasoning:reasoning]   # variable and direction, from the school's axes.txt
routes: [credentials-vs-reasoning]             # states an explicit rule for choosing between poles
evidence: none                # none | analogy | anecdote | asserted-observation | data
claims:                       # empirical claims hidden in the prescription
  - ...
falsifier:                    # what would show it wrong; empty is flagged
```

A clash is authored once, on either gem, as `opposes:` followed by `- <gem id>: <why they cannot both hold>`. A tension is authored the same way with `weighs:` and a reason saying what has to be weighed. The checker requires the two gems to sit on opposite poles of a shared axis, but that only validates structure: it does not say whether two claims really contradict. Every reason must start with `Case:` and name one concrete situation where both passages apply at once; if the two passages' conditions never hold together (peacetime and wartime, a rule and its named exception) they are branches of one thesis, not a clash or a tension. Before asserting either, apply the clash test in `.claude/skills/gem-authoring/SKILL.md` to the surrounding source text and get an independent read. Axes live in each school's `gems/<school>/axes.txt` as `name: pole | pole :: the plain question a reader is asking`.

Why this shape: structured claims (a condition, a prescription, a direction on an axis) make the tensions between claims listable and checkable. Only a reader who tests both claims against the source can say whether they really clash. `part_of` (the author's outline) is kept apart from `because` and `uses` (logic), since whether a sub-principle follows from its parent is itself an audit question.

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

## Tools

Stdlib Python 3. From the repo root:

```
python3 tools/gems.py check       # structure, cycles, layers; quotes and pages vs each school's own source
python3 tools/gems.py tensions    # per axis: gems on each pole, and which gems state a routing rule
python3 tools/gems.py clashes     # authored clashes (cannot both be followed), with the reason
python3 tools/gems.py weighs      # authored tensions to weigh (both can be followed), with the reason
python3 tools/gems.py coverage    # how much of a book its tenets explain
python3 tools/gems.py usage       # which tenets of which school rest on each foundation principle
python3 tools/letter.py SCHOOL    # draft notes to the author: their words, our reading, our suggestions
python3 tools/gemlint.py [--gem ID] [--summary]   # mechanical gem-quality rubric (tools/rubric.json); never auto-fixes
python3 tools/rubric.py report    # do the lint rules predict reviewer rejections? refuses a verdict below 10 reviews
python3 tools/rubric.py propose   # draft rubric changes for the owner (writes only with --write)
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

A local browser. Stdlib server, no build step, no external libraries; it re-reads the markdown whenever a file changes. It is read-only except for two append-only write paths, both going through the same scripts as the command line: review verdicts (`audits/reviews/log.jsonl`, plus a second-reader check on the gem) and the decision ledger. Every write needs a per-run token, a local Host header and no foreign Origin, and nothing in the UI can edit or delete a past entry or accept a gem.

- **How it works**: this README's structure, with live counts, a clickable foundation-to-quote chain, the tools, the glossary and good-gem/bad-gem examples. It opens on a first visit.
- **Review (N)**: my unchecked drafts, the ones most gems rest on first. Check one, or send it back with a reason; each verdict is logged with the rubric flags the gem had.
- **Decisions**: log a real prediction before the outcome, resolve it once, and see the per-school score.

**Where you are is always visible.** The top row has one tab per world: **Me** (your foundation), then one tab per school, then **+ Add a school**. A coloured bar says which you are in, and for a school it shows the path *1 My principles > 2 tenets > 3 rules*, each step clickable, so a school's tenets always point back to the principles of yours they rest on.

- **Me / My principles**: each principle is one collapsed row with a summary of which schools use it and how many tenets. Click to see why it holds, what would prove it wrong, and the tenets that rest on it; click a school name to go there.
- **School / Tenets**: one collapsed row per tenet showing which of your principles it rests on (or "native"). Expand for the reasoning and the rules that follow from it.
- **School / Rules**: the school's own principles with the author's words, grouped under tenets (or the book's own outline where it has one).
- **School / Tensions and Findings**: the questions a school's passages answer in more than one way, each with the situation, what to do and the author's words, plus any recorded clash or tension to weigh, and the audit findings. A tab appears only when the school has something to show in it.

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

Seven schools (Dalio, Berkshire Hathaway, a16z, Stoicism, Naval, Bezos, Taleb) and fifteen foundation principles. Every tenet, derivation and foundation principle is a first draft; nothing has been accepted, and the ledger is empty. The original pilot, Dalio's Work Principles chapter 5 (29 gems), is written up and partly retracted in `audits/work-5/REPORT.md`: an independent read found that its findings and 17 of its 19 clashes did not hold, and they were removed. Today there are no clashes, one tension to weigh (whether virtue alone suffices, among the Stoics) and no open findings; 21 tenet derivations were re-checked and 9 became native; a later two-sided check (an advocate for missed links, then a skeptic) made 6 tenets derived again and added parents to 4.
