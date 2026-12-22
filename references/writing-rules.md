# Writing rules for all rspec documents

- Write in the language set in `<spec>/rspec.json` (`lang`). Keep IDs, file names, template section headings (e.g. `## Acceptance criteria`) and template keywords (MVP, Later, Drop) in English; `/rspec:check` looks for those headings.
- Keep story frontmatter keys, the Given / When / Then keywords and JSON contract keys in English too.
- Own words only for the rspec track; see legal-notes.md. In the modernize track describe behaviour in plain words, but quoting your own code, messages and docs is fine.
- One fact per line, tagged with a confidence tag from discovery-checklist.md.
- Prefer concrete, testable statements ("Issue IDs increment per team: ENG-1, ENG-2") over vague ones ("issues have nice IDs").
- Feature IDs: `F-<MODULE CODE>-<NN>`, two-digit sequence, never reused. Module codes are 2–4 uppercase letters, defined in `<spec>/rspec.json`.
- Traceability: every API operation, schema and event lists the feature IDs it serves in `x-features`; every NFR names the features it constrains or `all`.
- When the rebuild deliberately differs from the original, say so explicitly and link the ADR.
- A landscape spec stays one product. A feature adopted from an alternative uses the terms, roles and values of `domain.md`, never the alternative's own names for them; its Sources name the candidate ID (`C-PLN-03`) and the research file.
- **Acceptance criteria quality bar** (every story, whatever the build engine):
  - Concrete: use example data a test can use as is: an identifier (ENG-12), a value (priority Urgent), a count (three selected issues), a name typed ("prio"). In a criterion's `then`, a code span is only for a state written in `domain.md` (`Done`); write every other literal plain or in quotes, since `check_spec.py` rejects a code span that is not a domain state.
  - Evidenced: end each criterion with its confidence tag (`[docs]`, `[api]`, `[observed]`, `[3p]`, `[code]` or `[inferred]`). The tag is for the expected result (the "then"), not the topic: `[docs]` or `[api]` only when the source states that result. If the source covers only part of it, split the criterion or tag it `[inferred]`. A rebuild choice that differs from what the original does is `[inferred]` and says so in Differences (a feature the original never had differs from nothing: its Differences is `none`). On a feature adopted from an alternative, `[docs]`, `[api]`, `[code]` and `[observed]` mean that alternative's sources, named under Sources; a result the rebuild designs itself is `[inferred]`, or `[3p]` when a published standard states it.
  - One behaviour per criterion, observable by a user or an API client, and within the feature's row in features.md.
  - Clean line: the criterion ends with its tag; citations (`repo@abc1234 path:line`, URLs) go under the story's Sources.
  - Identified: each criterion starts with its ID, `**F-ISS-01.AC2**` (contracts C1 in `contracts/v1/CONTRACTS.md`). IDs are never renumbered or reused; `check_spec.py` enforces C1 and the story sections (C2).
- Absence is a claim too. A line saying something does not exist (no such feature, setting, limit, screen or API field) names where it was searched ("not in the docs' Settings section or the API reference, 2026-11-11"); without that it is `[inferred]`. A bounded search never proves absence: "not found in X" is the fact, "the product has no X" is an inference.
- Do not invent precision. If a limit or behaviour is unknown, write `unknown` and add it to the module's open questions; in a story, when the answer changes a criterion's expected result, write it as `Open: unknown: <question> — probe: <what would settle it>` (it becomes an entry in `<spec>/unknowns.yaml`).
