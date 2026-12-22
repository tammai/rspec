---
name: audit
description: >
  This skill should be used when the user runs /rspec:audit or asks to audit, fact-check or
  verify a reverse spec: are its facts true, does it cover what the product documents, does it
  contradict itself, is anything missing. Runs the auditor subagents in parallel (fact-checker,
  coverage-auditor, consistency-auditor, and gap-analyst for a landscape or production spec),
  fixes the Important findings and lists the Minor ones. The pipeline runs it after tech, before handoff.
argument-hint: "[facts | coverage | consistency | completeness, optional; default all that apply]"
metadata:
  version: "0.16.0"
---

# /rspec:audit

Requires stage `tech` or later (coverage alone works from `discovered`). Reports go to `<spec>/audit/`. The audit rule: only Important findings change the spec; Minor findings are listed, not applied, unless the user asks.

1. Only when the fact-check is one of the parts to run (no part named in `$ARGUMENTS`, or `facts` named, or on resume `facts.md` missing): run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/audit_sample.py .` to draw the fact-check sample. A run of other parts leaves the sample alone: a new draw after the stories changed picks other criteria, and the verdicts in `facts.md` no longer match it. The sample: for each of `[docs]` `[api]` `[observed]` `[code]` `[inferred]`, `min(25, max(5, 20%))` criteria with a fixed seed (`<spec>/audit/sample.md` for the fact-checker, `sample.json` for the levels).
2. Launch **in a single message** (only the parts named in `$ARGUMENTS`, or on resume only those whose report is missing):
   - `rspec:fact-checker` with product, `<spec>`, the sample path, `sources`, `reference.run` and (landscape) `alternatives` from `rspec.json`, the path of `<spec>/features.md` and the plugin root;
   - `rspec:coverage-auditor` with mode `audit`, product, `<spec>`, `sources`, `focus`, `breadth` and the plugin root (it reuses `<spec>/audit/reference.md` from the features stage);
   - `rspec:consistency-auditor` with `<spec>`, `<contracts>`, `<decisions>` and the plugin root;
   - when `breadth` is `landscape` or `goal` is `production` (`progress.py` lists `completeness`): `rspec:gap-analyst` with mode `audit`, product, `<spec>`, `<contracts>`, `<decisions>`, `goal`, `focus`, the module list, `lang` and the plugin root.
3. When they return, read each report's Important section and fix the spec, one finding at a time:
   - **Fact:** retag the criterion `[inferred]`, split it, or correct the value to what the source says; a deliberate difference goes under the story's `## Open questions` as `Open: departure: <what>` and is decided as in `/rspec:stories`' departures step (asked now, with the DECISIONs below). A DECISION on an `[inferred]` criterion goes to the user with the options the fact-checker named (AskUserQuestion, up to 4 per question); under autopilot park it under `## Parked` in `<spec>/autopilot-log.md`. An Important UNSUPPORTED or DECISION finding that neither the sources nor the user settle now becomes an `open` entry in `<spec>/unknowns.yaml` on that criterion (`U-<nnn>` numbered on from the highest, `raised: audit <date>`), with the fact-checker's note as the probe, and a `- U-<nnn>: <question>` line in the story's `## Open questions` (as in `/rspec:stories` step 3; autopilot: also parked).
   - **Coverage:** a missing core or focus capability becomes a features.md row through `rspec:features` Triage (or a Drop row with a reason); never add a story without a row.
   - **Completeness:** a gap inside an existing feature becomes a criterion or failure mode of its story (re-run `rspec:story-writer` for that feature with the finding, then `/rspec:tech` in add mode if it needs an operation or field); a gap no feature owns becomes a features.md row through `rspec:features` Triage, with Origin `own` and, in a landscape spec, a `C-OWN-<nn>` row appended to `research/gaps.md` and adopted in `landscape.md`. A gap the user chooses to leave is recorded as a Drop row or a skipped landscape row, so the next audit reads it as decided. Under autopilot, add what `goal` requires (account security, permissions, data export and deletion for `production`) and park the rest.
   - **Consistency:** make the files agree with `domain.md` and the accepted ADRs; when `domain.md` itself is wrong or silent, fix it first. When the right answer is a product decision, ask the user (autopilot: take the side `domain.md` or the accepted ADR supports; if neither does, park it under `## Parked` in `<spec>/autopilot-log.md`).
4. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/audit_sample.py . --levels` (it writes `<spec>/audit/levels.json`: sampled criteria the fact-checker found SUPPORTED, and unsampled ones in a tag population whose sample has no CONTRADICTED, reach level 1; a criterion with its own finding, or edited after the draw (an Important fix in step 3), does not, and an `[inferred]` criterion never does: retag it with a source to earn level 1), then `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_spec.py .`, which writes those levels into `criteria.lock.json`; fix errors. A criterion edited afterwards drops back to level 0.
5. Write `<spec>/audit/summary.md`: the first line of each report, the `--levels` output line (level 1 count, copied, never computed by hand), the targets (fact accuracy at least 90% with 0 contradicted, coverage at least 90%, 0 Important contradictions left, 0 Important completeness gaps left), what was fixed, what was parked, and the Minor counts. Add a line to `<changelog>`. Reply with the scores, what you fixed and what is parked.
