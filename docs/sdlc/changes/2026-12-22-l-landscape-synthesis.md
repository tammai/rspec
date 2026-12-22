# Landscape specs: draw on alternatives and the rebuild's own design

## Why

rspec specified exactly one product. The request: keep doing that well, and widen the boundary, so a spec can also take what other available products and open-source projects do better and what reasoning about a complete, production-ready product adds. A whole-plugin audit came first; what it found is under Audit.

## Decisions

| Decision | Chosen | Ruled out |
|---|---|---|
| How to switch it on | `breadth: reference \| landscape` in `rspec.json`; absent means `reference` | Always on: product-rebuild depends on a spec that matches its reference, and existing specs must keep working (constitution VI) |
| Shape of the spec | One reference gives the module map, journey and vocabulary; everything else is a candidate that is adopted or skipped | Merging several products as equals: no stable module map, and two runs would not agree |
| Where findings live | Candidate IDs (`C-<CODE>-<nn>`, `C-OWN-<nn>`) in research files; one decision each in `landscape.md` | Leaving the choice in agent prose: nothing could check that a finding was decided (constitution II, IV) |
| Provenance | An `Origin` column in `features.md`, found by its header | A new source tag: tags are fixed by shared contracts v1, vendored and not ours to edit |
| Evidence tags | Unchanged. A tag says the kind of source; the story's Sources say which product. Own design is `[inferred]`, or `[3p]` when a standard states it | Sampling `[3p]` in the audit so such criteria reach level 1: a third-party source does not prove a product's behaviour |
| Departures | Adding what the reference lacks is not a departure; replacing what it does is (`deliberate-change`), linked from the landscape row | A departure per adopted feature: C5 is about differences from the reference, and the registry would drown |
| Verify | Features whose Origin has no `ref` are left out of the plan, the pending list and the level 2 figures, whatever `--only` names | Recording them as `unrecordable` one by one through a recorder: cost with a known answer |
| Completeness | One `gap-analyst` agent with two modes (discover, audit) and one checklist | A deterministic entity-lifecycle check: what counts as "delete" differs per product, so it is judgement |

## Acceptance criteria

- **AC-001** A landscape spec at stage `features-approved` or later fails `check_spec.py` while a candidate in `research/alt-*.md` or `research/gaps.md` has no row in `landscape.md`.
- **AC-002** A landscape spec fails when an in-scope feature has no Origin, when `landscape.md` is missing, when an adopt row names no feature, a skip row no Why, or an adopt row's Follows is not in its feature's Origin.
- **AC-003** An adopt row that follows something other than `ref` where the reference has its own behaviour, without `→ D-<nnn>`, is a warning before handoff and an error from handoff; a linked `D-<nnn>` must exist in `departures.yaml`.
- **AC-004** In any spec, an unknown Origin token, an unknown `breadth`, and an alternative whose code is a module code, reserved or malformed are errors; candidate IDs must use a listed alternative's code (`OWN` in `gaps.md`).
- **AC-005** `progress.py` lists `alt:<CODE>` and `gaps` for discovery after the module research, and for a spec widened after discovery reports `discover` and then `triage` with the undecided candidate IDs.
- **AC-006** `verify_report.py --plan` never lists a criterion of a feature the reference lacks, counts it under `skipped.not-in-reference`, and the summary reports such criteria apart from the level 2 figures; `progress.py` does not wait for them.
- **AC-007** `init_spec.py --breadth landscape` records it; without the option the spec is `reference`; any other value exits 2.
- **AC-008** `scorecard.py` prints the features by origin when any feature has one.
- **AC-009** A spec with no `breadth` passes every existing test unchanged, with one stated exception: AC-010.
- **AC-010** `progress.py` adds `completeness` to the audit's pending parts for a landscape spec and for goal `production` (with or without `breadth`), and not otherwise.
- **AC-011** A candidate ID not written plain, a research file matching no listed alternative, an unreadable file and wrongly typed `rspec.json` values are error lines, never a traceback or a silent pass; the ledger is checked as soon as it exists, before the features are approved.
- **AC-012** A Drop row whose Origin has no `ref` needs no departure link.

## Acceptance tests

| AC | Test (tests/test_landscape.py) |
|---|---|
| AC-001 | test_a_candidate_without_a_decision_is_an_error, test_a_decided_landscape_passes |
| AC-002 | test_landscape_spec_needs_the_ledger_and_an_origin_per_feature, test_skip_needs_a_reason_and_adopt_a_feature, test_adopt_row_and_feature_origin_must_agree |
| AC-003 | test_replacing_the_reference_behaviour_is_a_departure |
| AC-004 | test_origin_and_alternative_codes_are_checked_in_any_spec, test_candidate_ids_belong_to_a_listed_alternative |
| AC-005 | test_discover_waits_for_the_alternatives_and_the_gaps, test_a_spec_widened_after_discovery_researches_then_decides |
| AC-006 | test_verify_leaves_out_features_the_reference_lacks |
| AC-007 | test_init_records_the_breadth |
| AC-008 | test_scorecard_counts_features_by_origin |
| AC-009 | the 128 tests that existed before this change |
| AC-010 | test_audit_adds_completeness_for_landscape_and_production |
| AC-011 | test_a_candidate_id_that_is_not_plain_is_refused_not_ignored, test_hand_edited_values_give_error_lines_not_tracebacks, test_the_ledger_is_checked_before_the_features_are_approved, test_ledger_shape_is_checked |
| AC-012 | test_an_added_feature_can_be_dropped_without_a_departure |

Run: `python3 -m unittest discover tests`

## Must never break

- A spec without `breadth` behaves as before in every script, except that an audit not yet finished on a goal `production` spec gains the `completeness` part, and `verify_report.py --plan` prints one more key under `skipped` (`not-in-reference`, 0).
- `contracts/v1/` stays byte-identical to its source.
- An `[inferred]` criterion never reaches level 1 by audit.

## Audit

Read end to end: 13 skills, 9 agents, 13 scripts, the templates and references, shared contracts v1. Findings:

| Finding | Action |
|---|---|
| The spec could never be better than its one source: no place for another product's solution or for a capability no product has | This change |
| Completeness was checked only against the reference's own docs (coverage auditor), so what the reference lacks was invisible; goal `production` relied on a paragraph in prioritization.md | Completeness checklist, gap analyst in audit mode |
| ADR alternatives came from the model's general knowledge, not from how comparable products solved the problem | Scouts record each alternative's technical approach; `/rspec:tech` cites it |
| `templates/README.md` offered only `learn` and `personal-use` as the purpose | Fixed |
| `amend.py` prints `--only <feature>` (todo R2-9) | Left: product-rebuild parses that line, and the todo says to land both together |
| `verify_report.py` argument parsing, hidden-manifest ordering and the other open items in `docs/sdlc/todo.md` | Left: unrelated to this change, each is its own S-track fix |

## Out of scope

- A release (version bump, tag): RELEASE.md, on its own branch.
- Agents and skills are prompts: their behaviour is not covered by the unit tests. A run on a real product is the next check.

## Review

One independent review of the diff by a separate agent, which built throwaway specs and ran the scripts on bad input. It reported 19 findings; none was a wrong result on a well-formed spec.

Fixed, each with a test where it is a script behaviour:
- Tracebacks on hand-edited input: a list as an alternative's code, a non-UTF-8 or unreadable `landscape.md` or research file (recurring defect 2).
- A candidate ID written in bold, in backticks or malformed was silently not a candidate, so an undecided finding passed (constitution IV).
- The ledger was first checked after the user had approved it; it is now checked as soon as it exists.
- A spec widened at stage `discovered` was never sent to research.
- A ledger without the `Reference` column switched the departure rule off; a candidate could be decided twice.
- An unknown Origin token counted as "not in the reference" and dropped the feature from verify.
- Two functions disagreed on which files are an alternative's research; a file matching no alternative is now an error.
- Module code `ALT` collided with the `alt-` file prefix; a landscape with no candidates could not pass; the limit of 6 alternatives was prose only; `init_spec.py` ignored `--breadth=x` and a missing value.
- `amend.py` named a verify run for a feature the reference lacks; the scorecard counted Drop rows by origin and held own-design criteria against the `[inferred]` target.
- Nine prompt mismatches: what a rejected adopt does to its feature row, who writes a replacement's departure, the order of a triage with no IDs, Differences for a feature the reference never had, the pipeline's stage check after a widening, a missing `breadth` input, the autopilot key's place, where an alternative's checkout path is kept, and where the Origin column goes. A path for removing an alternative was added.

Fixed after the first pass:
- A row with an invalid Decision no longer counts as decided: `progress.py` sends its candidates to triage, as `check_spec.py` already refused the row.
- A skip row that names a feature is a warning.
- An empty ledger in a spec with no candidates returned before the "no row adopts it" warning; it now reaches it.
- Tests added for the cases the review ran by hand: a CRLF ledger with a BOM, a duplicate `L-` ID, and the three warnings.
