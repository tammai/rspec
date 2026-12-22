# The open verify and amend items of the todo list

## Why

`docs/sdlc/todo.md` held ten open items from the reviews of the verify work (2026-11-09, 2026-11-15): one about `amend.py`, eight about `verify_report.py`, one about `verify_run.py` on Windows. This change closes them.

## Decisions

| Decision | Chosen | Ruled out |
|---|---|---|
| A hidden criterion whose text changed | Below level 2. Its level rests on `verify/levels.json` from the last report: when that file holds another text hash for it, or no longer holds it (`amend.py` removes it), the summary lists it under `Hidden test, text changed` and it leaves `levels.json` | Keeping level 2: the hidden test proves the old wording, and a level nobody can check is a silent pass |
| No `levels.json` at all | The hidden criterion stays level 2, as before | Dropping it: a spec whose `levels.json` was never committed would lose every hidden level in one run |
| Way back to level 2 for such a criterion | None inside rspec: the test is outside the bundle. The summary says to redraw the holdout, then `/rspec:verify --only <ID>` | Listing it in `--plan`: an open test would put the hidden criterion where builders read |
| A note for an unknown criterion ID | Refused | Writing it without a hash: it could never be matched to a text |
| Notes written before the hash | Count as before | Ignoring them: every recorded reason of an existing spec would vanish |
| An open test recorded for a hidden criterion | The hidden entry wins, as before; a WARN names the open test | An error: the report's figures are still right |
| `--only` values | Commas or spaces, one or several arguments | Commas only: `--only A, B` unquoted used to read `A,` and drop `B` |
| `--scope=full` | Accepted (argparse) | Keeping the refusal: it existed only because the hand parser could not read it |
| The Windows item | The path pattern only, from Playwright's source (`forceRegExp`, and `createFileMatcher` trying the forward-slash form on Windows) | The working-folder half: the CRM wrapper that works around it is not on this machine, so the cause is unknown; reopened in the todo |
| product-rebuild's `lane_plan.py` message | Left to that repo's todo | Editing another repository from here |

## Acceptance criteria

- **AC-001** After an amend with a reference configured, `amend.py` prints `next: /rspec:verify --only <criterion ID>`.
- **AC-002** `verify_report.py --note …` and `--plan …` work with the root left out; a wrong outcome, an unknown criterion or a missing value exits non-zero with no traceback and writes nothing.
- **AC-003** A level 1 reason noted for another text of the criterion neither skips it in `--plan` nor appears in the summary; a line with no hash still does both.
- **AC-004** A hidden criterion whose text hash differs from the last report's is not in `levels.json`, is listed in the summary, and its manifest entry is kept.
- **AC-005** Re-running the report on a manifest whose first entry is hidden leaves the file byte-identical.
- **AC-006** An open test recorded for a hidden criterion gives one WARN and stays out of the manifest.
- **AC-007** A damaged manifest gives one error line, naming both ways out, from the report and from `--plan`, and the file is untouched.
- **AC-008** Playwright receives the test path escaped and with forward slashes.

## Acceptance tests

| AC | Test (tests/test_verify.py unless named) |
|---|---|
| AC-001 | tests/test_amend.py › test_amend_edits_logs_and_drops_to_level_0 |
| AC-002 | test_the_root_may_be_left_out, test_a_note_names_a_known_outcome_and_criterion, test_plan_only_names_features_or_criteria, test_plan_scope_full_adds_later_features |
| AC-003 | test_a_reason_noted_for_an_older_text_no_longer_counts |
| AC-004 | test_a_hidden_criterion_whose_text_changed_is_not_level_2 |
| AC-005 | test_a_rerun_keeps_the_order_of_a_mixed_manifest |
| AC-006 | test_an_open_test_for_a_hidden_criterion_is_warned |
| AC-007 | test_a_damaged_manifest_is_one_error_line |
| AC-008 | test_playwright_gets_the_test_path_as_an_escaped_pattern |

Run: `python3 -m unittest discover tests`

## Must never break

- A hidden entry survives a re-run unchanged and counts as level 2 while its text is unchanged (test_hidden_entry_survives_a_rerun_and_counts_as_level_2).
- The `--plan` JSON keys and the summary's sections for a spec with no hidden-stale criterion.
- product-rebuild calls: `verify_report.py <root>`, `--plan --only <IDs>`, `--note <ID> <outcome> "<reason>"`.

## Out of scope

- `progress.py` still counts a criterion as touched by any outcome line, stale or not.
- No run on Windows: AC-008 checks the argument, not Playwright's behaviour there.

## Review

No independent review ran.
