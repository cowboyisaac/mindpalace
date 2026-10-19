---
id: epi.P7
class: incomplete
confidence: 0.7
status: applied
gems: [epistemology.tenets.testimony-trust]
steelman: The ref line already says 'SEP', so a reader is not misled if they look.
routing_rule: Add `source_kind: primary | transcript | secondary` per source in `gems/schools.txt` or per rule, show it in the badge ('Author's words' versus 'A summary of the author'), and make `tools/letter.py` quote only primary or transcript sources as the author's own words.
---

## Claim

Every quote is shown as 'the author's words', but for the encyclopedia entries the words belong to the encyclopedia's authors, not to Popper, Kuhn or Lakatos.

## Evidence

- Testimony carries a reliability that depends on its source. A modern summary of a philosopher is secondary testimony, a different kind of evidence from the philosopher's own text, and a letter to Popper's school quoting it as his would misattribute.
- The epistemology school's 36 modern rules come from the Stanford Encyclopedia of Philosophy; their refs read 'SEP, Popper', but the badge says 'Author's words'. Berkshire's Munger rules come from third-party transcripts of his talks, which is better but still not the primary recording.

## Applied 2026-10-19

Finished: every rule must now carry `source_kind` (primary, transcript or secondary); `check` errors without it and `addrule.py` writes it. Backfilled 55 existing rules. Secondary quotes get their own badge and the letter says they are not the author's words.

## Unverified

Which of the Munger and Dalio texts are authorised editions.
