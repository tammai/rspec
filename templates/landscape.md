# Landscape

Every capability an alternative or the gap analysis put forward, and what this spec does with it. One row per capability; candidates that describe the same capability share a row. `/rspec:check` fails while a candidate has no row.

- **Reference**: how the reference product does it, in a few words; `—` when it lacks it.
- **Candidates**: the candidate IDs from `research/alt-*.md` and `research/gaps.md`.
- **Decision**: `adopt` or `skip`.
- **Follows** (adopt): whose approach the rebuild takes: `ref`, an alternative's code or `own`. The features named list it in their Origin.
- **Why**: the reason, from the criteria in synthesis.md. When the reference has its own behaviour and the rebuild follows something else, that is a departure: the Why ends `→ D-<nnn>`.

| ID | Capability | Reference | Candidates | Decision | Follows | Features | Why |
|---|---|---|---|---|---|---|---|
| L-001 | <capability a user would name> | <— or how the reference does it> | <C-PLN-03, C-OWN-02> | <adopt or skip> | <ref, PLN or own> | <F-ISS-07> | <reason> |
