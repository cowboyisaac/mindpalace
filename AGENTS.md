# Working agreement for agents in this repo

## Ask when unsure
If a request is ambiguous, or a choice would change the shape of the palace (the gem schema, which layer something belongs in, what counts as a core principle, how a tension is framed), ask a clarifying question before building. Prefer one short question with a recommended default over a long questionnaire. Do not ask about things the code, the README or this file already settle.

## Things that need the owner's judgment
- What a principle *means*, whether a clash is real, and which core a rule belongs under are judgments. Draft them, label them as drafts, and ask for review. Never mark a gem `accepted` on your own.
- Do not push, force-push or rewrite history without being asked. Do not commit anything under `sources/` (the book text is copyrighted and gitignored).

## Conventions
- Gems hold paraphrases, a short quote (25 words or fewer) and a page number, never the source's text. Every empirical claim should say what would prove it wrong.
- Layers: `gems/universal/` (holds for any reasoner) <- `gems/<school>/core/` <- the school's own rules. A school may rely only on itself and the universal roots.
- Show people meaning (titles, quotes, the reason for a clash), not IDs or graph jargon. Check any UI change in a browser before calling it done.
- Run `python3 tools/gems.py check --source sources/principles.txt` and both test files in `tests/` before committing.
