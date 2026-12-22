---
name: discover
description: >
  This skill should be used when the user runs /rspec:discover or asks to explore,
  map or research the modules, screens and flows of the product being reverse-specced.
  Splits the product into modules and runs one module-explorer subagent per module in
  parallel, then merges results into <spec>/screens.md. In a landscape spec it then researches
  each alternative (landscape-scout) and what none of them settles (gap-analyst).
argument-hint: "[landscape, optional: research only the alternatives and gaps of an existing spec]"
metadata:
  version: "0.17.0"
---

# /rspec:discover

Requires `<spec>/rspec.json` with stage `init` or later. Read `${CLAUDE_PLUGIN_ROOT}/references/discovery-checklist.md` first.

## 1. Build the module map (main session)
- Modernize track, or `code: true` (open-source product): build the map from the code (top-level packages, route groups, domain folders, database schemas) and the product's own docs, then the rest of this step as written. Give each subagent `track`, `code` and the source repo paths.
- If `modules` is set in the autopilot rules file (or the user lists modules), use that list as is.
- Otherwise anchor the split on the product's own top-level navigation: the sections of its main sidebar or menu and of its settings, as the help center's top-level navigation shows them. One module per top-level area; merge areas with only a few features into their nearest neighbour and split none unless it would hold more than about 30 features. Aim for 6–10 modules. Use the features page, the pricing page and the last 12 months of changelog only to place features inside that split, not to invent new modules. Two runs on the same product should get the same modules.
- Record the evidence for each module in its `sources` (the navigation page or help-center section it maps to).
- Give each module a 2–4 letter uppercase `code` (WS, TEAM, ISS, VIEW, PLAN, NOTI, INT, SET); in a landscape spec never `ALT` or an alternative's code.
- Write them to `<spec>/rspec.json` → `modules: [{"code","name","scope","sources":[urls]}]`.
- Show the list to the user in a few lines and continue unless they object. Merge or split modules on request.

## 2. Explore modules in parallel
- Launch one `rspec:module-explorer` subagent per module **in a single message**. If there are more than 8 modules, launch in batches of 8.
- Give each subagent: product name, module code/name/scope, the module's source URLs, the global sources from rspec.json, `lang`, the output path `<spec>/research/<code lowercased>-<slug>.md`, and the absolute path of `${CLAUDE_PLUGIN_ROOT}` so it can read the templates and references.
- On resume, keep the existing module map and launch subagents only for the pending module codes; build `screens.md` once all research files exist.
- Tell each subagent which neighbouring modules exist so it does not document their features (it may list cross-module dependencies).

## 2a. Alternatives and gaps (`breadth` `landscape`)
Run this once every module research file exists, since these agents compare against them. With `$ARGUMENTS` `landscape` (a spec past discovery that was widened), run only this section and step 4 below, and leave the stage as it is.
- Read `${CLAUDE_PLUGIN_ROOT}/references/synthesis.md`.
- Launch **in a single message** one `rspec:landscape-scout` per alternative in `rspec.json` → `alternatives` that has no `<spec>/research/alt-<code lowercased>-*.md` yet. Once every scout has returned, and only then, launch one `rspec:gap-analyst` in mode `discover` if `<spec>/research/gaps.md` is missing: it decides what no surveyed product settles, so it reads the scouts' files. On resume `pending` names them (`alt:<CODE>`, then `gaps`).
- Give each scout: the reference product, its alternative's entry from `rspec.json` (its `sources.checkout` is the local path when `code_read` is true), the module list, the paths of the module research files, `goal`, `focus`, `lang`, its output path and the plugin root. Give the gap analyst: mode, the reference product, `<spec>`, `goal`, `focus`, the module list, `lang` and the plugin root.
- As each returns, check each scout's file has Candidates, Technical approach and Sources, and `gaps.md` has Candidates and Checked and covered. Re-run one that came back thin. A scout that found fewer than three candidates is a finding, not a failure: say so, and ask whether to keep that alternative (autopilot: keep it and log it); dropping one follows Removing an alternative in `rspec:features`.
- Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_spec.py .` and fix candidate ID errors (a wrong code, a reused ID) in the research files.

## 3. Merge (main session)
- Read every research file. Check each has Screens, Features observed, Sources. Re-run a single `rspec:module-explorer` subagent for any module that came back thin.
- Write `<spec>/screens.md` from `${CLAUDE_PLUGIN_ROOT}/templates/screens.md`: a sitemap grouped by area, global overlays, and 3–6 main end-to-end flows that cross modules.
- Collect all open questions into a short list in the reply.
- Set `stage` to `discovered`, update `updated`, add a line to `<changelog>`.
- Reply: modules explored, number of candidate features per module, notable recent additions, and next step `/rspec:features`. Landscape: also the number of candidates per alternative and from the gap analysis (count the `C-` rows in the files), and the three with the strongest case.

## 4. After a widening (`$ARGUMENTS` `landscape`)
The new candidates have no decision yet, so `check_spec.py` reports each as an error. Run `/rspec:features triage` with no IDs: it decides the undecided candidates first and adds the adopted ones as features. Before the features are approved (stage `discovered`) there is nothing to triage: `/rspec:features` decides them in its synthesis step.
