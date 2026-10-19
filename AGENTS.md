# Working agreement for agents in this repo

## Ask when unsure
If a request is ambiguous, or a choice would change the shape of the palace (the gem schema, which layer something belongs in, what counts as a tenet, how a tension is framed), ask a clarifying question before building. Prefer one short question with a recommended default over a long questionnaire. Do not ask about things the code, the README or this file already settle.

## Things that need the owner's judgment
- What a principle *means*, whether a clash is real, and which tenet a rule belongs under are judgments. Draft them, label them as drafts, and ask for review. Never mark a gem `accepted` on your own; the checker also refuses it without a credence, a reopen condition and a check by someone other than the drafter (`claude`).
- The owner has said to push "once in a while": push at the end of a coherent batch whose checks and tests pass, and say that you did. Never force-push or rewrite history, and ask before pushing anything else. Do not commit anything under `sources/` (the book text is copyrighted and gitignored).

## Structure is computed by scripts, not by a model
Dependencies, dependents, cycles, layer and school rules, coverage, usage counts and gaps are answered by the stdlib scripts in `tools/` (`gems.py check|deps|roots|usage|coverage|gaps|clashes`, `outline.py`). Run them; do not read dozens of gem files and summarise them yourself, and do not spend model calls on anything a script can decide. Spend model effort only on judgments a script cannot make (what a principle means, whether two gems really clash, which tenet a rule follows from), and when you do, say it is a judgment. If a structural question has no script yet, write the script first.

## Use the fast loop before spending tokens
Fetching a text, finding an exact quote, checking whether a topic is already covered, and writing a rule from a quote are scripts: `tools/ingest.py`, `tools/search.py` (`--quote`), `tools/addrule.py`. Use them instead of reading large texts or asking an agent to copy quotes by hand; a quote you typed is a quote that can be wrong, and one the index returned is verbatim by construction. Run `sh tools/verify.sh` before committing. Delegate to an agent only the judgments (which tenet a rule follows from, whether two passages clash), and give it these tools.

## Predictions go in the ledger
When the owner makes or considers a real prediction or decision, offer to log it with `tools/ledger.py add` (a probability, how it will be judged, which principles were used) before the outcome is known, and resolve it when it is. Never backfill or edit a resolved entry. Do not invent credences for principles: use `tools/annotate.py credence` only with a stated basis.

## Keep the author's words apart from mine
Three voices, never mixed: the **author's words** (rules: a quote and a page), **my reading** (tenets, plain one-liners, why two passages clash) and **my own** (the foundation, audit findings, suggested improvements). A suggestion for improving a school goes in an audit finding and is labelled as the owner's, never into a rule or a tenet that reads as the author's. The owner will use these to write to the authors, so anything stated as the author's must be a checked quotation.

## Coherence is a requirement, and one problem means the whole class
- Every state of the repo must be coherent: no claim, relation, count or sentence that a careful reader would find contradicted, unsupported or illogical. Do not ship something incoherent and plan to fix it later.
- When you find one problem, do not patch the instance. Name the class it belongs to (every surface that asserts the same kind of thing in the same way), check the whole class, and fix or remove all of it in the same change. If a surface cannot be made coherent, remove the whole surface rather than keep the part you could not check. Say in your reply what the class was and what you swept.
- A relation a model asserted (a clash, a tension, a tenet's derivation, an axis pole, a routing rule, a rubric mapping, an audit finding) is unverified until an independent reader who did not write it has tested it against the source. Passing `check` only means the structure is valid. Do not ship such a relation on its author's say-so.

## Conventions
- Gems hold paraphrases, a short quote (25 words or fewer) and a page number, never the source's text. Every empirical claim should say what would prove it wrong.
- Layers, bottom to top: **foundation** (`gems/foundation/`, the owner's own meta principles) <- **tenets** (`gems/<school>/tenets/`, a school's meta principles; derived from the foundation or marked native) <- **rules** (`gems/<school>/rules/`, the school's concrete principles). Use these three names everywhere (code, UI, docs, replies). A school may rely only on itself and the foundation. The foundation is the owner's: propose additions as drafts and ask, never add them silently.
- Epistemology is the method, not a school: what counts as a good gem is set by the foundation's epistemic principles, and every criterion in `tools/rubric.json` names the principle it rests on (`rests_on`). To change a criterion, say which principle justifies it or what evidence from the review log contradicts it; the owner bumps the rubric version.
- A clash is a claim that two passages cannot both be followed, not that they use different words or sit on opposite ends of an axis. `check` only validates structure. Before asserting one, apply the clash test in `.claude/skills/gem-authoring/SKILL.md` to the surrounding source text, and get an independent read from someone who did not write the reason. Check first whether the two passages' conditions are disjoint: then they are branches of one conditional thesis, not a clash or a tension. Every `opposes:`/`weighs:` reason names one concrete situation where both apply at once, and a borderline pair (reader confidence below 0.7) is removed, not kept.
- Show people meaning (titles, quotes, the reason for a clash), not IDs or graph jargon. Check any UI change in a browser before calling it done.
- Every foundation principle and tenet gets a plain one-liner (`plain:`) a non-expert can repeat, and supporting facts in `support:` written `claim :: source`. Only add a fact you have a source for, and say in the source line how far you checked it (search listing only, page opened, and so on). Prefer the academic statement first, the relatable line beside it.
- To add a school, run `tools/new_school.py` and draft its tenets from its primary texts; get quotes from the source itself (never from quote sites) and let `check` verify them. Keep full source texts in the gitignored `sources/`; commit only short quotes. Mark every tenet derivation as a draft.
- Run `sh tools/verify.sh` before committing.
