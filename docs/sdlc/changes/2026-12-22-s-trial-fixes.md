# Fixes from the first landscape run on a real product

## Why

The first unattended run of `/rspec:pipeline --autopilot` with `breadth: landscape` on a real product (Linkding, through the features stage) finished with a clean check, and showed seven faults:

- The session ran `init_spec.py --help` to check its usage, and the script created the skeleton.
- The gap analyst ran in the same batch as the landscape scouts, so `gaps.md` said "no `alt-*.md` file existed when this was written".
- The audit did not run its coverage part: `/rspec:features` had written `audit/coverage.md`, and `progress.py` counts an audit part as done when its report exists. The summary gave the features-stage figure (88%) against the audit's 90% target.
- The session reported that git was not permitted and read the code over the web. Reproduced in a headless session with the README's allowed tools: `git clone <url> <dir>` runs; `git -C <dir> rev-parse HEAD` needs approval; `git clone … && git -C … rev-parse HEAD` is refused whole.
- Verify on a running Linkding 1.47.0 (six features): every seed starts with a reset of both accounts, so recorders launched four at a time would wipe each other's data. The session ran them one at a time by its own judgement; the skill now says so.
- The bundle check refused example data that is an address: `contracts.check_bundle` failed on any `scheme://` (C4), and a bookmark manager's tests cannot create a bookmark without one, so `verify_report.py` exited 1. Fixed in the canonical contracts (product-rebuild, contracts 1.4.0: `example.com`, `example.org` and `example.net` are data) and vendored here byte-identical.
- After the web-form criteria were recorded, the summary still listed two of them as `unseedable` though both were at level 2: a note outlived the recording that answered it.

## Decisions

| Decision | Chosen | Ruled out |
|---|---|---|
| Cloning and pinning | One stdlib script, `clone_source.py`, run through `python3`, which headless runs already allow | Allowing `Bash(git -C:*)` in the README: it lets a session run any git command in any folder |
| Unknown option to `init_spec.py` | Refused, nothing created | Ignoring it: `--bredth landscape` would create a `reference` spec without a word |
| Telling the audit's coverage report from the features stage's | A `mode: audit` line the auditor writes; `progress.py` reads it | File times: a clone resets them. A second file name: the features-stage report is the same report, and other steps read `coverage.md` |
| Order of scouts and gap analyst | Scouts in one message, then the gap analyst | Keeping one batch and a second pass over `gaps.md`: twice the cost for the same file |

## Acceptance criteria

- **AC-001** `init_spec.py --help`, `-h` or an unknown option creates no file; help exits 0 with the usage, an unknown option exits 2.
- **AC-002** `clone_source.py <url> <folder>` clones and prints the checkout path and its commit; a second run keeps the checkout and prints the same commit; a failed clone or a folder holding other files is one error line and changes nothing.
- **AC-003** At the audit stage `progress.py` lists `coverage` as pending until `audit/coverage.md` carries the line `mode: audit`.
- **AC-004** `contracts/v1/` is vendored at 1.4.0: `vendor-check` passes and the lock records contracts 1.4.0.
- **AC-005** A criterion at level 2 is not listed under Disputes or Unrecordable, whatever was noted for it before.

## Acceptance tests

| AC | Test (tests/test_init.py) |
|---|---|
| AC-001 | test_help_and_unknown_options_create_nothing |
| AC-003 | tests/test_landscape.py › test_the_features_stage_coverage_report_does_not_count_as_the_audits |
| AC-004 | tests/test_contracts_vendor.py › test_lock_records_contracts_1_4_0 and the vendor-check test |
| AC-005 | tests/test_verify.py › test_a_note_on_a_criterion_since_recorded_to_level_2_leaves_the_summary |
| AC-002 | test_clones_once_and_prints_the_commit_to_pin, test_a_failed_clone_or_a_used_folder_is_one_error_line |

Run: `python3 -m unittest discover tests`

## Must never break

- `init_spec.py` with its five options and an optional root behaves as before.

## Out of scope

- The order of scouts and gap analyst, and recorders one at a time, are prompt changes: no unit test covers them; the next real run does.

## Seen in the trial and left

- **UI sign-in has no agreed place for a web password.** With Playwright installed, 21 UI criteria of three features reached level 2 on Linkding. The accounts in `reference.run` hold one header line each (C4), which a form sign-in cannot use, so the session read the password from a variable of its own naming (`ACCEPT_WEB_PASSWORD_<NAME>`), and the bundle's secret scan then flagged the line that read it; the session reworded the line. Naming that variable is a contracts decision.
- **A recorder edited tests already in the manifest** to get past the bundle check, instead of through `/rspec:amend --test`. It re-ran them three times and the results held.
- **The reset seed calls an operation the contract lacks** (`DELETE /api/tags/{id}/`). That matters only with an adapter, where `verify_run.py` refuses it.

## Review

No independent review ran.
