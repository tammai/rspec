# Changelog

All notable changes to the rspec plugin. Format follows [Keep a Changelog](https://keepachangelog.com/); versions follow [SemVer](https://semver.org/).

## [Unreleased]

## [0.18.0] - 2026-12-23

### Added

- **Form sign-in for UI tests** (shared contracts 1.5.0, vendored). When a product's pages sign in only through
  a form, set `reference.run.ui_login` to `form` and `ACCEPT_LOGIN_<NAME>` to `username:password` for each
  account. `/rspec:verify` checks the variables in its preflight and the recorder reads them; it used to invent
  a variable and write the username into the test. Absent, `ui_login` is `header`, as before.

### Changed

- Every script prints its usage for `-h` or `--help` and runs nothing. `audit_sample.py --help` used to draw a
  new sample over the old one, which left the audit's verdicts without their criteria.
- `/rspec:audit <part>` draws the fact-check sample only when the fact-check is one of the parts.
- The recorder keeps its scratch files in `<spec>/verify/fail-output/`; they used to be left in the system's
  temporary folder, which a headless session may not clean.
- `verify_run.py` runs nothing when the test holds a line the bundle check refuses (a URL that is not example
  data, a secret) and names the line. A recorder used to find out after the test was in the manifest and edit
  it there; the recorder is now told such a test changes only through `/rspec:amend --test`.
- The bundle's secret scan no longer flags a key whose value is read from an `ACCEPT_` variable (contracts 1.5.0).

## [0.17.0] - 2026-12-22

### Added

- `scripts/clone_source.py <repository URL> <folder>` clones an open-source product's code and prints the commit
  to pin. `/rspec:init` uses it for the reference and for each open-source alternative.

### Changed

- Shared contracts vendored at 1.4.0: an acceptance bundle may hold example addresses on `example.com`,
  `example.org` or `example.net` (the host exactly). `verify_report.py` used to exit 1 on every seed and test of
  a product whose records are addresses, such as a bookmark manager. The writing rules and the recorder name the
  three hosts.
- `/rspec:verify` launches recorders one at a time when their seeds reset data they share; four at once made one
  recorder's reset wipe another's seed.
- `/rspec:discover` launches the gap analyst after the landscape scouts have returned, so `research/gaps.md` is
  checked against what the alternatives add. It used to run beside them and read none of their files.

### Fixed

- A headless run could not read an open-source product's code: the allowed tools let `git clone` through but not
  the command that pins the commit, and a chained command is refused whole, so the session fell back to the web
  view. The README's allowed tools no longer need `git`.
- `verify_report.py` kept a criterion under Disputes or Unrecordable after it was recorded to level 2; a note
  on a criterion now at level 2 no longer appears.
- `/rspec:audit` never ran its coverage part: `/rspec:features` had already written `audit/coverage.md`, so
  `progress.py` took it as done and the audit reported the figure from before the stories and contracts existed.
  The coverage auditor now writes `mode: features` or `mode: audit` on the report's second line, and only an
  audit-mode report counts.
- `init_spec.py --help` (and any option it does not know) created the spec skeleton. It now prints its usage, or
  refuses the unknown option, and creates nothing.

## [0.16.0] - 2026-12-22

### Added

- **Landscape specs.** A spec no longer has to stop at the one product it describes. With `breadth: landscape` in
  `rspec.json` (asked by `/rspec:init`, or `--breadth landscape`), the spec starts from the reference product and
  also draws on its alternatives and on its own design:
  - `/rspec:init` finds the alternatives (competing products and open-source projects, at most 6) and records them
    in `rspec.json` → `alternatives`. It also takes a kind of product instead of a name and proposes the reference.
  - `/rspec:discover` runs one new `landscape-scout` agent per alternative and the new `gap-analyst` agent, after
    the module research. Each finding is a candidate with an ID: `C-<CODE>-<nn>` in `research/alt-<code>-<name>.md`,
    `C-OWN-<nn>` in `research/gaps.md`.
  - `/rspec:features` decides every candidate in the new `<spec>/landscape.md` (adopt or skip, with a reason, by
    `references/synthesis.md`) and gives each feature an `Origin` (`ref`, an alternative's code, `own`). Replacing
    the reference's behaviour is a departure (`→ D-<nnn>`). The user approves the decisions with the feature list.
  - `check_spec.py` checks the alternatives, every Origin, every candidate ID, and that each candidate has a
    decision that agrees with the features it names.
  - `/rspec:verify` leaves out features the reference lacks (`skipped.not-in-reference` in the plan, a line in the
    summary); they no longer count against the level 2 target.
  - Stories, contracts, ADRs and the fact-check read the alternative a feature came from; the consistency audit
    checks that adopted features still make one product.
  - `/rspec:pipeline` drives a spec widened after discovery: `progress.py` reports `discover` with `alt:<CODE>` or
    `gaps` pending, then `triage` with the undecided candidate IDs.
  - `scorecard.py` prints the features by origin, and leaves own-design criteria out of the `[inferred]` share.
  - A Drop row of a feature the reference never had (Origin without `ref`) needs no departure link.
  - At most 6 alternatives; a module may not use the code `ALT` in a landscape spec.
- **Completeness audit.** `/rspec:audit` runs the `gap-analyst` in audit mode for a landscape spec and for goal
  `production`: it checks the finished spec against `references/completeness-checklist.md` and writes
  `<spec>/audit/completeness.md`. `progress.py` lists `completeness` among the audit's pending parts for those
  specs.

### Changed

- A spec without `breadth` is `reference` and behaves as before; `init_spec.py` writes `reference` unless
  `--breadth landscape` is given, and now refuses `--breadth=x` and a missing value. `templates/features.md` gains an `Origin` column, read by its header, so older
  tables without it still parse.
- An audit already under way on a goal `production` spec gains the `completeness` part; a finished audit
  (`audit/summary.md` exists) is not reopened.
- `amend.py` names the criterion in its `next: /rspec:verify --only <ID>` line, so one amend re-records one
  criterion instead of its whole feature.
- `verify_report.py` reads its arguments with argparse: the project root may be left out before any option
  (`--note` no longer takes its values for the root), `--only` takes IDs separated by commas or spaces, and
  `--scope=full` is accepted.
- `verify_report.py --note` refuses a criterion ID that is not in the stories, and records the criterion's text
  hash. A level 1 reason noted for an earlier wording no longer keeps an amended criterion out of the plan or in
  the summary. Lines written before this release carry no hash and count as before.
- A criterion whose test product-rebuild's holdout hid is level 2 only while its text is the one the last report
  saw. After an amend or a hand edit it is listed under `Hidden test, text changed` in the summary and leaves
  `verify/levels.json`, until the holdout is redrawn and the criterion recorded again.

### Fixed

- `verify_report.py` keeps each manifest entry where it was, so re-running it on a manifest with hidden entries
  no longer reorders the committed file.
- `verify_report.py` warns when an open test was recorded for a criterion that has a hidden entry; the hidden
  entry stays and the open test is left out, as before.
- A damaged `acceptance/manifest.json` error also says the file can be deleted and rebuilt from the run log.
- `verify_run.py` gives Playwright the test path as an escaped forward-slash pattern. Playwright reads the
  argument as a regular expression, so a Windows path's backslashes matched no file.

## [0.15.1] - 2026-11-17

### Fixed

- **`check_spec.py` says when it changes the criteria lock's content.** A rewrite after a contracts upgrade, a new
  departure, a level change or a changed criterion prints `criteria.lock.json updated: <what changed>; commit it,
  and if a gate locked it, reopen and relock it`. Before, the lock changed silently, and a gate that had locked it
  failed with "locked artifact modified" and no hint why. A rewrite that only fixes line endings stays silent.

## [0.15.0] - 2026-11-17

### Added

- **`check_spec.py --no-lock`** runs every check, writes nothing, and fails when `criteria.lock.json` is out of
  date with the stories, for a gate that hashes the committed lock (product-rebuild S1–S4 item 4h). It refuses
  `--mark-tech`, which writes `rspec.json`.

### Fixed

- **The criteria lock stays LF on Windows checkouts.** `init_spec.py` and `check_spec.py` add
  `<spec>/criteria.lock.json text eol=lf` to the project's `.gitattributes` (commit it), and `check_spec.py` rewrites
  a lock that a `core.autocrlf=true` checkout left with CRLF, which used to break a gate's hash of it. An existing
  spec gets both from its next `/rspec:check`.
- **Recorded UI tests wait for hydration.** The criterion recorder waits until a server-rendered page has hydrated
  before filling a form, and checks each value held (S1–S4 item 5a).

## [0.14.0] - 2026-11-16

### Added

- **Verify through a reference adapter.** A rebuild whose locked contract isn't the reference's API (REST over the
  reference's GraphQL) can set `reference.run.adapter` (`start`, `stop`, `base_url_env`) in `rspec.json`. The
  adapter is a pass-through service that serves `openapi.json` by calling the reference. `verify_run.py` runs HTTP
  tests against it, refuses a test or seed that requests a path `openapi.json` lacks, and stops as `not run` when
  the adapter doesn't answer. `check_spec.py` checks the fields. UI and mobile tests still run against the
  reference. This is step 1 of product-rebuild's contract-shaped tests design (tammai/product-rebuild#9, item 6).

### Fixed

- **`check_spec.py` accepts a departure with an accepted equivalence trace.** Shared contracts 1.3.1, vendored
  from product-rebuild, accept the match rule `equiv-trace:<name>` that product-rebuild's `equiv.py accept`
  writes into a workbench's `docs/departures.yaml`; before, the check failed with `unknown rule equiv-trace:…`
  (same bug as [tammai/bug-hunter#36](https://github.com/tammai/bug-hunter/issues/36)).

## [0.13.0] - 2026-11-15

Makes verify cheaper. A CRM rebuild measured `/rspec:verify` at about 540M tokens (14.3M fresh), 71% of the
project's spend, about 48k fresh tokens per proven criterion. These changes target the waste it found.

### Added
- **Full failing output for the judge.** A failing run whose output or failure message is longer than 300
  characters (UI, mobile, or an HTTP json check quoting a large response) writes the whole text to `<spec>/verify/fail-output/<criterion>-<UTC>-<n>.txt`. That folder git-ignores
  itself, because the output can quote a token. The `runs.jsonl` line keeps the 300-character tail and names the
  file as `output`. The judge reads it, so Expected and Received are no longer cut off and no second capture pass
  or judge round is needed. Delete the folder once the disputes are judged.
- **An unreachable reference stops the run.** `verify_run.py` first checks that `ACCEPT_BASE_URL` answers, and
  checks again after every failed run. Any status counts as an answer except a gateway's 502, 503 or 504. A TLS
  certificate the client rejects also stops the run, because run_http would fail every HTTP test on it. The reason
  names only the scheme, host and port, never a key or password in the URL. When the reference does not answer, the run is logged
  `not run` (`reference unreachable: …`), no further run is made, and the script exits 3. The recorder then stops
  the whole verify. When Docker died mid-sweep, 181 such runs had been logged as failures and were run again.
- **`verify_report.py --plan [--scope mvp|full] [--only <IDs>]`** prints the criteria to record, grouped by
  feature, and writes nothing. Without `--only` it skips criteria already at level 2 or whose latest outcome is a
  level 1 reason. `--only` takes feature or criterion IDs of any priority except Drop. It never lists a criterion
  whose test product-rebuild's holdout hid.
- **`rspec.json` `verify_scope`** (`mvp` or `full`); `check_spec.py` rejects any other value.

### Changed
- **Verify records MVP criteria by default.** The verify scope is `--scope`, then `verify_scope`, then `mvp`.
  `scope: full` still writes every story, and the report still counts Later criteria. They are recorded when a
  slice builds them (`--only <criterion IDs>`, which product-rebuild 3.2.0's step 0 prints). To record everything
  up front as before, set `verify_scope: full`.
- **Flaky is judged per test version.** Each run records `test_sha256`, a hash of the test file. When any of a
  criterion's runs carries a hash, only the runs of the current file's content count, so a failure recorded while
  the test was being rewritten no longer pins it at flaky. A test edited since its last run is not level 2 until
  it runs again. The hash reads CRLF as LF, so a checkout's line endings never change it. Runs logged before 0.13.0 carry no hash and keep the old rule, so existing levels don't move
  until the criterion's test is run again.
- **`progress.py` tracks verify per criterion.** A module stays pending while a criterion in verify scope has no run
  and no outcome. Previously one line from the module was enough, so a resume could skip unrecorded features once
  recording went per feature.
- **Short agents.** One `criterion-recorder` runs per feature in the plan (it used to be one per module), is
  briefed with paths, and stops after about 40 steps. A criterion red after 2 attempts (it used to be 3) goes to a
  fresh `verify-judge`.

### Fixed
- **Windows:** `verify_run.py` resolves `npx` and `maestro` to their full paths, so the e2e and mobile runners no
  longer fail with FileNotFoundError on `npx.cmd`.

## [0.12.1] - 2026-11-11
### Changed
- **Contracts 1.3.0** (vendored byte-identical from product-rebuild f4ac06e): `check_lock` rejects a criterion tagged `inferred` at level 1, as C3 says since 1.2.0. `check_spec.py` now lowers such a level, left by an audit or a lock from before 0.12, to 0 with a warning to rerun `audit_sample.py --levels`, instead of failing; the lock records `"contracts": "1.3.0"`.

### Fixed
- **`departures.yaml` with invalid UTF-8** is reported as an error instead of a traceback, as `unknowns.yaml` already was.
- **The lock at handoff.** When the only errors are open unknowns blocking handoff, `check_spec.py` still writes `criteria.lock.json`, so the criteria they name show level 0 instead of the level of the last clean run; any other error leaves the lock as it was.

## [0.12.0] - 2026-11-11
### Added
- **Tracked unknowns, `<spec>/unknowns.yaml`.** A question the sources can't answer, and whose answer changes a criterion's expected result, used to be an `## Open questions` line that `/rspec:stories` emptied. Now story writers flag it as `Open: unknown: <question> — probe: <what would settle it>`, and step 3 moves each one it can't answer into `unknowns.yaml` (`U-<nnn>`, the criteria or features it blocks, the probe, `status: open | resolved | accepted`), leaving a `- U-<nnn>:` line in the story. The audit adds one for an Important finding it can't settle; `/rspec:amend` resolves one. `check_spec.py` validates the file (unknown keys and statuses are errors) and every `- U-<nnn>:` line in a story's `## Open questions`, and holds every criterion an open unknown names at level 0 in `criteria.lock.json` (a warning names it) until it is resolved, with evidence, or accepted by the user; the audit and verify levels come back on the next run. An open unknown in scope warns before handoff and is an error from stage `handoff` on; `/rspec:handoff` settles them first, and the build plan lists accepted ones per slice as known risks. A spec without the file checks exactly as before.

### Changed
- **`[inferred]` criteria no longer reach level 1 in the audit.** `audit_sample.py --levels` used to count NOT-CONTRADICTED as confirmed, so a clean `[inferred]` sample raised every `[inferred]` criterion, sampled or not, to level 1, beside facts a source states. Level 1 now needs SUPPORTED, and an `[inferred]` criterion earns it only by being retagged with a source. `[inferred]` stays in the fact-check sample, which still catches CONTRADICTED and DECISION. Existing specs pick this up the next time `audit_sample.py --levels` and `check_spec.py` run. Contracts 1.2.0 states the same rule in C3 (below).
- **Absence claims name their search scope.** `references/writing-rules.md` and the discovery checklist: a line saying something does not exist names where it was searched, or it is `[inferred]`; a bounded search never proves absence. The module explorer applies it to its research, the coverage auditor to Drop rows that say the product lacks something.
- **Contracts 1.2.0** (vendored byte-identical from product-rebuild aeff427). C3's level 1 needs a SUPPORTED verdict, and an `[inferred]` criterion never reaches it by audit; no field or format changes. `criteria.lock.json` and `acceptance/manifest.json` now record `"contracts": "1.2.0"`.
- **Research files open with a question checklist.** `templates/research-module.md` gains `## Questions` (question, the evidence that answers it, status); the module explorer writes it before researching, marks each question answered, partly or open at the end, and its reply reports the three counts.

## [0.11.1] - 2026-11-09
### Added
- **Rules-recall test for OSS-mode discovery**, ported from product-rebuild 3.0.0 when it retired its Rule Cards (`docs/MIGRATION-3.md` row 9). `tests/fixtures/rules-recall/` holds a small Rails billing codebase written for the fixture and `gold.yaml`, its 33 known business rules (defaults, error handlers and rules split across files among them). `scripts/rules_recall.py <project> --model <tier>` scores a spec written from that code: a rule is found when a `domain.md` line or a `[code]` criterion cites `path:line` inside one of its locations, and strict when that line also names the values a test would assert on. It prints recall and strict recall with the rspec version and model tier, the missed rules, and citations that match no gold rule (the gold set may be short). Every other check measures precision; this is the one that notices discovery finding fewer rules. It sets no threshold: a change to the module explorer or story writer briefs states its before-and-after numbers here. The run procedure is in the fixture's README; no baseline run is recorded yet.

## [0.11.0] - 2026-11-09
### Added
- Shared contracts v1 vendored byte-identical in `contracts/v1/` (contracts 1.1.1: an sdlc spec question routes to rspec without a verifier), with a test that fails when the copy drifts from its `MANIFEST`.
- **Criterion IDs** (contracts C1): every acceptance criterion starts with `**F-<CODE>-<NN>.AC<n>**`, never renumbered or reused.
- `scripts/migrate_criteria.py <spec>`: gives the criteria of an existing spec their IDs in file order, turns `Edge cases` into `Failure modes` lines marked `→ TODO` for the next `/rspec:stories` pass, moves text after a criterion's tag (`repo@commit path:line` citations) unchanged into `Sources`, adds the missing story sections, and changes nothing on a second run.
- **Departures registry** (contracts C5): features approval writes `<spec>/departures.yaml`, one `D-<nnn>` entry per Drop or accepted simplification; story `Differences from the original` lines link them. A difference found later (a story writer's `Open: departure:` note, or an unlinked Differences line in an older spec) is decided by the user once, at the end of `/rspec:stories`; autopilot proposes and parks it. `check_spec.py` errors on a Differences line without a link, a link to a missing entry and an entry without `decided_by`; a proposed entry (autopilot), and a Drop row in `features.md` without its `→ D-<nnn>`, are warnings until handoff and errors from then on. The lock lists each criterion's departures.
- **Stale tech pointer**: `/rspec:tech` ends with `check_spec.py --mark-tech`, which records which criteria the contracts were written from; when the stories change after that (a stories re-run, an amend), `check_spec.py` warns `tech is stale` until tech runs again.
- **One production-readiness checklist**: product-rebuild's GP items merged into `templates/production-readiness.md` (a drill is performed, not described; authorization against domain.md's permissions; container scanning; every NFR's Verification run on the production candidate; restore into a clean environment and one migration rollback; one-command deploy, upgrade path, top-three runbooks and an incident dry run; a Documentation category), plus two optional categories handoff keeps only when they apply: Parity with the reference and Client app.
- README: headless runs stop background subagents when the session ends (known limit); under `claude -p` the pipeline launches its subagents as foreground calls.
- **PRD without a second summary**: with the sdlc engine, handoff writes sdlc's `prd.md` itself, a short paragraph per section linking into the SRS, and tells `/sdlc:setup` to use it as is.
- **Audit covers every tag**: `audit_sample.py` samples `min(25, max(5, 20%))` criteria of each of `[docs]` `[api]` `[observed]` `[code]` `[inferred]` with a fixed seed (it sampled only `[docs]` and `[api]`). The fact-checker re-observes `[observed]` read-only through Playwright when a reference is configured (else checks the research note), checks `[code]` at the pinned commit, and asks of each `[inferred]` criterion whether a source contradicts it and whether the user should decide it (parked under autopilot).
- **Level 1 from the audit**: `audit_sample.py --levels` turns the fact-checker's verdicts into level 1 (sampled and confirmed, or unsampled in a population whose sample has no contradiction; never a criterion with its own finding); `check_spec.py` writes it into the lock while the criterion's text is unchanged.
- **`/rspec:verify`** (level 2), optional after the audit: preflight of the reference (`reference.run` in `rspec.json`: `local`, `url` read-only, or `none`), a `reference-seeder`, one `criterion-recorder` per module (at most 4 at once) writing contracts C4 tests, and a fresh `verify-judge` (`spec-wrong`, `test-wrong`, `unrecordable`) for each criterion still red after 3 attempts. `scripts/verify_run.py` runs a test three times and logs every run; `scripts/verify_report.py` decides level 2 and flaky from that log and writes `verify/summary.md`, `acceptance/manifest.json` and the levels `check_spec.py` puts into the lock. `progress.py` and `/rspec:pipeline` have the new step (`--until verify`); autopilot rule `verify`. HTTP tests run through the vendored `contracts.py`, Playwright and Maestro through their own commands; CLI criteria stay level 1 until contracts settle a CLI format. `verify_report.py` keeps every `acceptance/manifest.json` entry marked `visibility: hidden` as it was and counts its criterion at level 2, so a re-run after product-rebuild's holdout split keeps the hidden tests, whose files sit in the holdout repo, and the MVP level 2 share.
- **`/rspec:amend`**: the only path for a criterion or a recorded test to change after handoff. `scripts/amend.py` checks the new text against contracts C1 before writing, keeps the ID (a new criterion gets the next unused number), drops the criterion to level 0, writes a changelog line, regenerates the lock and names `/rspec:verify --only <feature>`; `--test` removes a wrong recorded test for re-recording; `--finding` takes a `finding-v1` that contracts route to rspec (a reproduced spec gap, or an sdlc spec question) and records its ID; any other unreproduced finding is refused.
- **Criteria lock** (contracts C3): `check_spec.py` writes `<spec>/criteria.lock.json` on every passing run. A criterion whose text changed since the last lock drops to level 0 and is listed as `needs re-verify`.
### Changed
- Story template and `story-writer` follow contracts C2: `Failure modes` (each line → a criterion or `MNB-<n>`), `Must never break`, and `Open questions` after `Sources`. `Edge cases` is removed.
- `check_spec.py` checks stories with the vendored `contracts.py`: grammar, example data, one source tag and the C2 sections are errors (they were warnings). `→ TODO` failure modes from migration are warnings.
- Build plan: each slice lists its criterion IDs and names the acceptance bundle (`<spec>/acceptance/`); a slice is done when every criterion with a level 2 test passes it against the build and every other criterion has a builder test. `check_spec.py` warns about a slice that leaves out a criterion ID.
- Both CLAUDE.md templates: cite criterion IDs, never restate them; bundle tests are read-only. The sdlc variant uses `- **AC-001** → F-ISS-01.AC2`; the Claude Code variant says how to run the bundle against the build.

### Known issues
- The 02 acceptance re-run on the gophish → bigin-phish spec missed the audit targets after the 0.11 stories pass: fact accuracy 91.4% with 5 `[inferred]` criteria contradicted (all restated to the reference's code), coverage 91.9% (target met), and 23 Important consistency findings (4 fixed, 3 in part, 16 parked). Cause: tech was not re-run after the stories pass rewrote 111 stories, so the contracts no longer matched them. The `tech is stale` pointer in this release now flags that state. The tech re-run and re-audit were skipped by the user's decision; verify level 2 was not run (no runnable reference).
- Headless runs (`claude -p`) stop subagents still running in the background when the session ends; see README, Autopilot.

## [0.10.1] - 2026-11-07
### Added
- `/rspec:site` extraction snippets for three things the Apple MacBook Air run had to measure by hand (`references/site-extract.md`):
  - **E. Gradient-filled text:** every headline painted with `background-clip: text`, grouped by fill. On the Apple page it found 14 such headlines in one call: 12 share one gradient and 2 are filled with an image.
  - **F. Scroll-reveal timing:** samples opacity and offset as hidden content scrolls into view, and says whether the effect plays once or follows the scroll. On the Apple page it corrected the hand-made spec: reveals settle in about 600 ms (not 1 s), labels drop 4 px into place while headlines rise, and the headlines follow the scroll.
  - **G. Carousels:** every row that scrolls sideways, with item size, gap, radius, edge bleed, snap and controls. On the Apple page it found 5 carousels; the hand-made pass had spotted 1.
### Changed
- The `/rspec:site` skill runs the new snippets, and the spec template has a headline-fill row, scroll-reveal details under Motion and a Carousels line under Interactions.

## [0.10.0] - 2026-11-07
### Added
- **`/rspec:site <url>`**: a standalone playbook to rebuild a marketing site or landing page with the same taste and UI/UX. It observes one page read-only at 375, 768 and 1440 (and dark mode), runs the read-only extraction snippets in `references/site-extract.md` through Playwright, and writes `docs/site/<name>/site-spec.md` (vibe, tokens, components, section anatomy, interactions, at most ten acceptance criteria), `tokens.json` (W3C DTCG) and `tokens.css`. It takes the system, never the text, images, icons or fonts; licensed fonts get a free substitute. It does not touch the `rspec.json` pipeline.

## [0.9.9] - 2026-11-07
Four Minor frictions the gophish → bigin-phish run surfaced (it reached handoff and met every audit target: facts 97.4%, coverage 92%, 0 contradictions).
### Fixed
- `/rspec:check` errors, instead of silently parsing zero slices, when build-plan.md uses `### Slice N` headings (the parser and template want `## Slice N`). A run once read 88 cut slices as "none".
- The research PII check no longer flags format placeholders and example addresses (`local@domain.tld`, `user@example.com`); a real address is still flagged, now quoted.
- The domain.md roles check skips a placeholder Operations cell (e.g. `_(tech fills)_`), which the features stage leaves for tech to fill.
- The domain.md enumeration check warns when a Name cell matches no schema property of that name (a vacuous pass before), so the Name must be the exact property name.

## [0.9.8] - 2026-11-06
Edge-input robustness, from six bugs the bug-hunter surfaced by reading the scripts (it could not run its repros on Windows; each was reproduced by hand and fixed test-first).
### Fixed
- `scripts/scorecard.py` no longer crashes on a feature row with an empty name (`ZeroDivisionError` in the MVP-name match).
- `scripts/scorecard.py` tokenises names in any script, not just ASCII: a non-English name like "Đăng ký" now yields real words (`{đăng, ký}`) instead of fragments (`{k, ng}`) that let unrelated names collide. English scoring is unchanged (the two v0.9.5 runs still score 90% overlap).
- `/rspec:check` matches build-plan feature coverage by whole ID, so `F-ISS-10` is no longer counted as present when only `F-ISS-100` is in the plan.
- `/rspec:check` reports a clean error instead of a traceback for a contract file whose top level is not a JSON object, for `rspec.json` with `"modules": null`, and for a request body whose `x-entity` schema file is itself invalid JSON.

## [0.9.7] - 2026-11-06
The audit that measured the v0.9.5 runs is now part of the pipeline.
### Added
- **`/rspec:audit`**, run by the pipeline after tech and before handoff. Three subagents in parallel write reports to `<spec>/audit/`:
  - `rspec:fact-checker` checks a fixed-seed sample of 25 `[docs]` and 25 `[api]` criteria (`scripts/audit_sample.py`) against the sources they cite, judging the expected result, not the topic.
  - `rspec:coverage-auditor` builds a reference list from the product's docs navigation and last 12 months of changelog, without reading the spec, and maps it to features.md.
  - `rspec:consistency-auditor` finds contradictions between `domain.md`, stories, features.md, NFRs, ADRs, contracts and the build order.

  The main session fixes the Important findings (retag or correct a fact, add a missing core capability through triage, make files agree with `domain.md` and the accepted ADRs), parks product decisions under autopilot, lists the Minor ones, and writes `audit/summary.md` with the scores. Targets: fact accuracy ≥ 90% with none contradicted, coverage ≥ 90%, no Important contradictions left.
- **Coverage pass before feature approval:** `/rspec:features` runs the coverage auditor before the approval gate and adds a row (or a reasoned Drop) for each missing core or focus capability. The audit later reuses the same reference list.
### Changed
- `progress.py` reports `next: audit` between tech and handoff until `audit/summary.md` exists; `--until audit` stops there. Handoff requires a finished audit.

## [0.9.6] - 2026-11-06
Fixes from auditing the two v0.9.5 Linear runs (fact-check, coverage, consistency): the specs were accurate (82–90%) and covered 85% of Linear's documented capabilities, but each had 16–18 important internal contradictions.
### Added
- **`domain.md`: one source for shared rules.** Written after the feature list is approved: a roles × actions permission table, every enumeration used in more than one place, limits and defaults, identifier formats. Stories, NFRs and contracts use and cite it instead of restating rules. `/rspec:check` errors when an operation's `x-roles` or a schema `enum` differs from it. Most contradictions in the audit were restated rules that drifted (who may create API keys, team key length, an owner role that stories ruled out).
- `/rspec:check` errors when a request body marked `x-entity` uses a field its entity schema lacks, and warns on required server-set fields (`id`, timestamps) that are not `readOnly`.
### Changed
- **Data model first, then the API on top of it.** The tech stage runs data-model and nfr together, then api against the written schemas, so the two no longer drift on field names and owners.
- A cross-module need that `merge_deps.py` cannot add (it would close a cycle) is never dropped silently: split or move a feature, or park it. After the stories, the main session reconciles every story with `domain.md` and the others.
- **The evidence tag is for the expected result**, not the topic: `[docs]` or `[api]` only when the source states that result; otherwise split the criterion or tag it `[inferred]`.
- `progress.py` reports `next: parked`, not `done`, while autopilot decisions are still open; conflicts and still-needed ADRs are parked too.
- Tech agents can run Bash to validate their JSON.
### Fixed
- `scripts/scorecard.py` counts the inferred share over acceptance criteria only (Differences are `[inferred]` by rule), and matches MVP names by shared content words, which agrees with a reading by meaning (90% for the two v0.9.5 runs).

## [0.9.5] - 2026-11-06
One quality bar for every spec, whatever the build engine. It combines the strengths of the two full-scope Linear runs: one tagged 93% of its criteria and kept the MVP on the focus; the other had more concrete criteria and a deployment-aware architecture.
### Changed
- **Acceptance criteria quality bar** (writing-rules.md, story-writer, story template): every criterion uses example data a test can use as is (`ENG-12`, priority Urgent, three selected issues) and ends with its evidence tag.
- **Focus in the MVP:** every focus area gets a step in the core journey, and the MVP holds the features that make that area work end to end, not just one of them.
- **Architecture as concrete without a deployment target:** with `deploy` undecided, the stack ADR recommends a target (and a runner-up) and designs for it; handoff records the accepted one. Tech always drafts a platform ADR with the target's limits and sizes the NFRs to them.
### Added
- `/rspec:check` warns on criteria without an evidence tag and on contracts that mix snake_case and camelCase property names.
- `scripts/scorecard.py` reports the tagged-criteria share (target ≥ 90%).

## [0.9.4] - 2026-11-06
Better evidence and fewer contradictions, from the full-scope Linear runs (43–47% of story facts were `[inferred]`).
### Added
- **`[api]` evidence tag.** Init looks for the product's machine-readable API schema (a public GraphQL schema, an OpenAPI file, typed SDK sources) and records it in `sources.api`. Module explorers and the data-model agent read it first for entities, fields, enums and limits, tagged `[api]`; a fact the schema settles is never `[inferred]`. `scripts/scorecard.py` already counts the tag.
### Fixed
- NFRs are read against the ADRs: tech fixes or flags an NFR a recommended decision cannot meet, and handoff updates NFRs after the ADRs are accepted (the Workers run had offline editing in the NFRs and no offline support in the sync ADR).
- Story writers no longer add capabilities that no feature row describes; they note the idea as an open question for triage (the Workers run grew an "Asks" form that features.md did not have).

## [0.9.3] - 2026-11-06
Steadier results between runs, from comparing the two full-scope Linear runs (231 vs 182 features, 55% MVP overlap by name).
### Changed
- **Modules follow the product's own navigation.** Discover takes one module per top-level area of the product's sidebar, menu and settings (6–10 modules), records the page each maps to, and uses features, pricing and changelog only to place features. A rules file can pin `modules` so repeat runs share one split.
- **One feature size.** A feature is one capability a user would name, deliverable in one build change: about 3–8 acceptance criteria. Smaller items merge (status, priority and assignee are one "issue properties" feature); bigger ones split.
- **MVP from the core journey.** features.md starts with a `## Core journey` of 6–10 steps; the MVP is the features those steps touch plus their dependencies, and each MVP reason cites its step.
- **Slices by criteria budget.** Without sdlc a slice holds about 30 acceptance criteria (0.9.2 capped it at 8 features); with sdlc it stays at 10 per slice, since sdlc takes about 10 per change.
### Added
- `scripts/scorecard.py` scores a finished spec, or compares two runs: MVP overlap by feature name, feature-count spread, inferred share of facts, slices over budget. Targets: overlap ≥ 80%, spread ≤ 15%, inferred ≤ 30%, no slice over budget.

## [0.9.2] - 2026-11-06
Fixes found by the full-scope end-to-end runs on Linear.
### Added
- **Triage.** `/rspec:features triage F-INT-23=Later …` moves features between Drop, Later and MVP at any stage. It writes only the new stories, adds only their contracts (tech add mode) and slots them into the build plan, without rerunning the pipeline. A priority edited by hand in features.md shows up as `next: triage` in `progress.py`, and `/rspec:pipeline` runs it. Drop is a recorded decision ("outside the focus" is a valid reason) that you can triage later.
- Story writers put a need on a later module in `also_needs`; `scripts/merge_deps.py` moves it into `depends_on` after the last round unless it would close a cycle or make an MVP feature need a Later one.
- `ui_only: true` in a story's frontmatter: the check no longer expects a contract for a feature with no data of its own.
- features.md has a `Research ID` column, so story writers find a renumbered feature in its research file.
### Fixed
- `/rspec:check` resolves every `$ref` in the contracts and errors on one that points nowhere.
- Without sdlc, a slice holds at most 8 features (before: 3–8 slices in all, which gave slices of 50 features at full scope); the check warns on a bigger one. Releases group around one area where the dependencies allow.
- The api and data-model agents get one field-name casing (camelCase unless the stack says otherwise).
- The check errors when the build plan still includes a Drop feature.

## [0.9.1] - 2026-11-06
### Fixed
- Autopilot builds no longer pass `--autopilot` to `sdlc:start`. In sdlc that flag marks a headless session started by its `autopilot.py`, which runs one part and ends, so every slice needed extra resumes before review and ship. The pipeline now asks sdlc for autopilot in words, which runs every part, Review and Ship in the same session.

## [0.9.0] - 2026-11-06
### Changed
- **Full spec by default.** New `scope` setting: `full` (default) writes a story and contracts for every feature except Drop; MVP decides only what is built first. `mvp` keeps the old MVP-only spec. Specs made before 0.9.0 have no `scope` and stay MVP-only; add `"scope": "full"` to extend one.
- Stories are written in rounds of batches of about 10 per module, MVP first, so a resume always has the MVP complete. A Later feature may depend on MVP or Later features; an MVP feature still depends only on MVP.
- The build plan is grouped into releases: release 1 is the MVP, Later features follow in releases 2 and up. `--until release-<N>` stops the build after a release.
### Added
- **Deployment target.** `/rspec:init` and autopilot ask where the rebuild will run (`deploy`: Cloudflare Workers, Vercel, a VPS, local only…). The stack ADR must fit it and say which targets its choice rules out, and sdlc setup gets it. `/rspec:check` warns from the tech stage on when it is empty.

## [0.8.5] - 2026-11-06
### Fixed
- sdlc is never set up before the spec is finished: the stack always comes from the spec's accepted stack ADR. 0.8.4 still set up sdlc before the run when a stack was given up front; a given stack is now only a preference the ADR weighs. Under autopilot the build pauses once after handoff for `/sdlc:setup`.

## [0.8.4] - 2026-11-06
Fixes found by the end-to-end run building Linear with sdlc.
### Fixed
- The stack is decided once, by the user, for both rspec and sdlc. Before, autopilot asked for `/sdlc:setup` before the run, and setup scaffolded a stack that the spec's ADR then had to adopt. Now, with a stack given up front, setup uses it and the stack ADR records it; with the stack undecided, setup waits until the ADRs have chosen it, and the build stage pauses for it.
- Handoff writes the accepted stack ADR's choice into `rspec.json` → `stack`; `/rspec:check` warns at handoff when it is still empty.

## [0.8.3] - 2026-11-06
Fixes for four bugs found by bug-hunter, each reproduced by a separate verifier.
### Fixed
- `check_spec.py` and `progress.py` run from inside the spec folder (`.` or no argument) now find the contracts and ADRs; before, they looked in `docs/docs/` and could pass an invalid contract as OK.
- `depends_on: F-X-01` written as a single value counts as a one-item list, instead of being split into characters.
- Files saved with a UTF-8 BOM (Windows PowerShell 5, some editors) are read correctly; before, a story lost its frontmatter and rspec.json failed to parse.
- An escaped pipe (`\|`) in a Markdown table cell no longer shifts the columns of features.md, nfr.md, threat-model.md or data-migration.md.

## [0.8.2] - 2026-11-06
Fixes for building with sdlc, found by the Linear end-to-end run.
### Fixed
- With sdlc, the build plan is cut so that no slice has more than 10 acceptance criteria; a bigger story is a slice of its own. Before, handoff also asked for 3–8 slices, which forced oversized ones.
- If the engine becomes sdlc after the plan was cut, `progress.py` sends the pipeline back to re-cut the slices not yet started, instead of building oversized ones.
- Autopilot with build engine sdlc asks for `/sdlc:setup` before the run starts (headless: stops at once), instead of stalling at setup's own questions mid-run.

## [0.8.1] - 2026-11-06
Fixes from an end-to-end autopilot run on Linear.
### Fixed
- `progress.py` reports `next: done` once the pipeline has finished, instead of asking for the check again.
- `/rspec:check` reports every dependency cycle in one run, not one per run.
- Story writers no longer create cycles between modules: modules are put in dependency order and a feature may depend only on its own or earlier modules.
- The api and data-model agents share one entity list, so `$ref`s match the schema files.
- `init_spec.py --name` sets `working_name`.
- Handoff with build engine `none` still writes the CLAUDE.md section, matching `progress.py`.
### Changed
- `/rspec:check` does not ask under autopilot: it fixes errors once and parks the rest.
- The explorer, story-writer and tech-analyst agents can use Edit.
- Feature behaviour lines are capped at about 20 words.
- Reported counts come from the files, never from a subagent's own report (an agent miscounted its NFRs).

## [0.8.0] - 2026-11-05
### Added
- Autopilot: `/rspec:pipeline --autopilot [rules.json]` runs unattended. It asks everything once (or reads `rspec-autopilot.json`), applies your rules at every gate (features, ADRs, build engine, risks), logs each decision in `autopilot-log.md` and parks what no rule covers. The build runs sdlc with `--autopilot`. Production deploys are never automatic.
- `/rspec:check` and `progress.py` report parked decisions; headless usage documented in the README.

## [0.7.0] - 2026-11-05
### Added
- Modernize track for your own products: `/rspec:pipeline` asks for the track (rspec or modernize) when it starts a spec. Modernize collects source repos, current and target stack, drivers and strategy (rewrite by default, strangler fig or refactor in place), and defaults to goal `production`.
- Discovery from code (`[code]` tags with `path:line`), parity-based priorities, stories as characterization of current behaviour.
- Open-source products in the rspec track: `/rspec:init` offers to read the code, pinned to a commit; discovery and tech learn from routes, models and migrations and copy nothing; `/rspec:check` requires the repo and commit.
- `data-migration.md` (mapping with a validation per row) from `/rspec:tech`; `cutover-plan.md` (rollback required) and a Cutover readiness category from `/rspec:handoff`; `/rspec:check` enforces them.

## [0.6.0] - 2026-11-05
### Added
- `goal: production` for rebuilds that will serve real users: prioritization keeps account security, permissions, audit trail, data export and deletion in the MVP.
- NFRs have a Verification column (test, monitor or review); required for every NFR in production specs.
- `threat-model.md` (STRIDE per entry point, each threat mitigated by an NFR or feature) from `/rspec:tech` in production specs.
- `production-readiness.md` from `/rspec:handoff`: security, performance, reliability, observability, operations, privacy, accessibility and legal items. After the last slice the pipeline hands each open category to sdlc and finishes only when every item is checked with evidence.

## [0.5.0] - 2026-11-05
### Added
- sdlc monorepo layout: the SRS goes to `docs/specs/<name>/`, contracts to `packages/api-contract/v1/`, ADRs to `docs/adr/`, the spec changelog into the spec folder. Detected from `.sdlc/config.json` packages, `apps/` or `packages/api-contract/`; stored as `paths` in `rspec.json`.
- `scripts/init_spec.py` (cross-platform) replaces `init_spec.sh`; the check and progress scripts find the spec in `docs/` or `docs/specs/<name>/`.
### Changed
- Skills, agents and the CLAUDE.md sections use the layout paths instead of fixed `docs/` paths. Specs made before 0.5 keep working: no `paths` means the single-repo layout.

## [0.4.0] - 2026-11-05
### Added
- Build with sdlc: `/rspec:handoff` asks for the build engine (sdlc, Claude Code or none), runs `/sdlc:setup` when needed, keeps slices to about 10 acceptance criteria and writes an sdlc-specific `CLAUDE.md` section.
- `/rspec:pipeline` gains a build step: one `/sdlc:start` per build-plan slice, resumed across sessions from sdlc's own state files; stories are marked done as their slice ships.

## [0.3.0] - 2026-11-05
### Added
- `/rspec:handoff` stage: ADR approval gate, `docs/build-plan.md` (MVP in dependency order, in vertical slices) and a `CLAUDE.md` build section.
- Machine-readable contracts from `/rspec:tech`: `docs/openapi.json` (OpenAPI 3.1), `docs/schemas/*.schema.json` (JSON Schema 2020-12), `docs/asyncapi.json` (AsyncAPI 3.0) for realtime events.
- Traceability: operations, schemas and NFRs list the feature IDs they serve (`x-features`); `/rspec:check` validates the JSON and the IDs.
- Story frontmatter (`id`, `module`, `priority`, `depends_on`, `status`) and Given / When / Then acceptance criteria; `/rspec:check` rejects dependency cycles and MVP features that depend on Later ones.
- `progress.py --build-order` and build status counts, so a build can span sessions.
### Changed
- README rewritten as a quick start, with Standards and Building sections.
- NFRs grouped by ISO/IEC 25010 quality characteristic.
- Specs made with 0.2: re-run `/rspec:stories` to add story frontmatter and `/rspec:tech` to add the contracts; `/rspec:check` says which.
### Security
- `module-explorer` has an explicit tool list again (no Bash, read-only browser tools) and treats web content as untrusted.
- `/rspec:check` warns when a research file contains an email address.
### Fixed
- Skills fall back to `python` when `python3` is not found.

## [0.2.0] - 2026-11-05
### Added
- `/rspec:pipeline` drives the whole spec end to end, with pause, stop, status and continue across sessions (`scripts/progress.py`, checkpoint in `docs/rspec.json`).
- Marketplace manifest, install instructions, release runbook, tests for the scripts.
### Fixed
- Agent frontmatter now parses; agents previously lost their description, model and tools.
- `module-explorer` can use browser MCP tools.
- `/rspec:check` catches every leftover story template placeholder.
- Skills launch agents by their namespaced names (`rspec:...`).
### Changed
- All text in English; default docs `lang` is `en`; section headings stay in English.

## [0.1.0]
- First version.
