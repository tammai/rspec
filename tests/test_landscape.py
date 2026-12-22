import json, tempfile, unittest
from pathlib import Path
from helpers import project, run, story

ALTS = [{"code": "PLN", "name": "Plane", "kind": "oss", "sources": {"docs": "https://example.com/docs"}}]
HEAD = "| ID | Module | Feature | Behaviour | Priority | Reason | Research ID | Origin |\n|---|---|---|---|---|---|---|---|\n"
ALT = "# Plane\n\n| ID | Module | Capability |\n|---|---|---|\n| C-PLN-01 | ISS | Issue templates |\n| C-PLN-02 | ISS | Estimates |\n"
GAPS = "# Gaps\n\n| ID | Module | Capability |\n|---|---|---|\n| C-OWN-01 | ISS | Undo for bulk edits |\n"
LEDGER_HEAD = ("# Landscape\n\n| ID | Capability | Reference | Candidates | Decision | Follows | Features | Why |\n"
               "|---|---|---|---|---|---|---|---|\n")
LEDGER = LEDGER_HEAD + ("| L-001 | Issue templates | — | C-PLN-01 | adopt | PLN | F-ISS-02 | saves retyping |\n"
                        "| L-002 | Estimates | — | C-PLN-02 | skip | | | outside the focus |\n"
                        "| L-003 | Undo for bulk edits | — | C-OWN-01 | adopt | own | F-ISS-03 | a bulk mistake is costly |\n")


def landscape(stage="stories", rows=(("F-ISS-01", "ref"), ("F-ISS-02", "PLN"), ("F-ISS-03", "own")), ledger=LEDGER,
              research=None, config=None):
    table = HEAD + "".join(f"| {i} | ISS | Feature | Does it | MVP | J1 | | {o} |\n" for i, o in rows)
    files = {"features.md": table}
    if ledger is not None:
        files["landscape.md"] = ledger
    if research is None:
        research = {"iss-issues.md": "# ISS", "alt-pln-plane.md": ALT, "gaps.md": GAPS}
    cfg = {"breadth": "landscape", "alternatives": ALTS}
    cfg.update(config or {})
    return project(stage=stage, features=[(i, "MVP") for i, _ in rows], research=research, files=files, config=cfg)


class Landscape(unittest.TestCase):
    def test_a_decided_landscape_passes(self):
        r = run("check_spec.py", landscape())
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("landscape", r.stdout)

    def test_a_candidate_without_a_decision_is_an_error(self):
        ledger = LEDGER.replace("| L-002 | Estimates | — | C-PLN-02 | skip | | | outside the focus |\n", "")
        r = run("check_spec.py", landscape(ledger=ledger))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("ERROR landscape.md: C-PLN-02 (research/alt-pln-plane.md) has no decision", r.stdout)

    def test_landscape_spec_needs_the_ledger_and_an_origin_per_feature(self):
        r = run("check_spec.py", landscape(rows=(("F-ISS-01", ""),), ledger=None))
        self.assertIn("ERROR features.md: MVP F-ISS-01 has no Origin", r.stdout)
        self.assertIn("ERROR landscape.md missing", r.stdout)

    def test_adopt_row_and_feature_origin_must_agree(self):
        r = run("check_spec.py", landscape(rows=(("F-ISS-01", "ref"), ("F-ISS-02", "ref"), ("F-ISS-03", "own"))))
        self.assertIn("ERROR landscape.md: L-001 follows PLN but the Origin of F-ISS-02 does not list it", r.stdout)

    def test_skip_needs_a_reason_and_adopt_a_feature(self):
        ledger = LEDGER_HEAD + ("| L-001 | Issue templates | — | C-PLN-01, C-PLN-02 | skip | | | |\n"
                                "| L-003 | Undo | — | C-OWN-01 | adopt | own | | costly |\n")
        r = run("check_spec.py", landscape(ledger=ledger))
        self.assertIn("ERROR landscape.md: L-001 is skipped without a Why", r.stdout)
        self.assertIn("ERROR landscape.md: L-003 is adopted but names no feature ID", r.stdout)

    def test_replacing_the_reference_behaviour_is_a_departure(self):
        ledger = LEDGER.replace("| L-001 | Issue templates | — |", "| L-001 | Issue templates | per-team templates |")
        r = run("check_spec.py", landscape(ledger=ledger))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN  landscape.md: L-001 follows PLN where the reference has its own behaviour", r.stdout)
        self.assertIn("ERROR landscape.md: L-001 follows PLN", run("check_spec.py", landscape("handoff", ledger=ledger)).stdout)
        linked = ledger.replace("saves retyping |", "saves retyping → D-001 |")
        r = run("check_spec.py", landscape(ledger=linked))
        self.assertNotIn("L-001 follows", r.stdout)
        self.assertIn("ERROR landscape.md: D-001 is not in departures.yaml", r.stdout)

    def test_origin_and_alternative_codes_are_checked_in_any_spec(self):
        table = HEAD + "| F-ISS-01 | ISS | Feature | Does it | MVP | J1 | | JIRA |\n"
        r = run("check_spec.py", project(files={"features.md": table}))
        self.assertIn("ERROR features.md: F-ISS-01 Origin 'JIRA' must be ref, own or an alternative's code", r.stdout)
        bad = [{"code": "ISS", "name": "A", "kind": "oss"}, {"code": "OWN", "name": "B", "kind": "product"},
               {"code": "QQ", "name": "C", "kind": "saas"}]
        out = run("check_spec.py", project(config={"breadth": "wide", "alternatives": bad})).stdout
        for msg in ("breadth 'wide' must be", "code ISS is also a module code", "code OWN is reserved",
                    "kind 'saas' must be 'product' or 'oss'"):
            self.assertIn(msg, out)

    def test_candidate_ids_belong_to_a_listed_alternative(self):
        research = {"iss-issues.md": "# ISS", "alt-pln-plane.md": ALT.replace("C-PLN-02", "C-JRA-02"),
                    "gaps.md": GAPS.replace("C-OWN-01", "C-PLN-09")}
        out = run("check_spec.py", landscape(research=research)).stdout
        self.assertIn("research/alt-pln-plane.md: C-JRA-02 must be C-PLN-<nn>", out)
        self.assertIn("research/gaps.md: C-PLN-09 must be C-OWN-<nn>", out)

    def test_a_candidate_id_that_is_not_plain_is_refused_not_ignored(self):
        for written in ("**C-PLN-02**", "`C-PLN-02`", "C-PLN-2", "c-pln-02"):
            research = {"iss-issues.md": "# ISS", "alt-pln-plane.md": ALT.replace("C-PLN-02", written), "gaps.md": GAPS}
            r = run("check_spec.py", landscape(research=research))
            self.assertIn(f"candidate ID '{written}' must be written plain", r.stdout)

    def test_hand_edited_values_give_error_lines_not_tracebacks(self):
        alts = [{"code": ["PLN"], "name": "x", "kind": "oss"}, None, {"code": 7}] + ALTS
        root = landscape(config={"alternatives": alts})
        (root / "docs" / "landscape.md").write_bytes(b"# caf\xe9\n")
        (root / "docs" / "research" / "alt-old-gone.md").write_text(ALT, encoding="utf-8")
        for script in ("check_spec.py", "progress.py"):
            self.assertNotIn("Traceback", run(script, root).stderr, script)
        out = run("check_spec.py", root).stdout
        for msg in ("code ['PLN'] must be 2-4 uppercase letters", "alternatives entry 2 must be an object",
                    "landscape.md: cannot be read as UTF-8", "alt-old-gone.md: matches no alternative in rspec.json"):
            self.assertIn(msg, out)

    def test_the_ledger_is_checked_before_the_features_are_approved(self):
        ledger = LEDGER_HEAD + "| L-001 | x | — | C-PLN-01 | maybe | | | |\n"
        out = run("check_spec.py", landscape("discovered", rows=(("F-ISS-01", ""),), ledger=ledger)).stdout
        for msg in ("L-001 Decision 'maybe' must be adopt or skip", "C-PLN-02 (research/alt-pln-plane.md) has no decision",
                    "MVP F-ISS-01 has no Origin"):
            self.assertIn("ERROR ", out)
            self.assertIn(msg, out)
        self.assertEqual(run("check_spec.py", landscape("discovered", ledger=None)).returncode, 0)

    def test_a_row_with_an_invalid_decision_leaves_its_candidate_open(self):
        root = landscape(ledger=LEDGER.replace("| skip | | | outside", "| maybe | | | outside"))
        self.assertIn("ERROR landscape.md: L-002 Decision 'maybe' must be adopt or skip", run("check_spec.py", root).stdout)
        out = json.loads(run("progress.py", root).stdout)
        self.assertEqual((out["next"], out["pending"]), ("triage", ["C-PLN-02"]))

    def test_a_skipped_row_that_names_a_feature_is_warned(self):
        r = run("check_spec.py", landscape(ledger=LEDGER.replace("| skip | | |", "| skip | PLN | F-ISS-02 |")))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARN  landscape.md: L-002 is skipped but names a feature", r.stdout)

    def test_a_ledger_with_crlf_and_a_bom_reads_the_same(self):
        root = landscape()
        (root / "docs" / "landscape.md").write_bytes(b"\xef\xbb\xbf" + LEDGER.replace("\n", "\r\n").encode())
        r = run("check_spec.py", root)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("landscape", r.stdout)

    def test_a_ledger_id_listed_twice_is_an_error(self):
        r = run("check_spec.py", landscape(ledger=LEDGER.replace("| L-003 |", "| L-001 |")))
        self.assertIn("ERROR landscape.md: L-001 is listed twice", r.stdout)

    def test_missing_research_and_an_unadopted_feature_are_warned(self):
        r = run("check_spec.py", landscape(research={"iss-issues.md": "# ISS"}, ledger=LEDGER_HEAD))
        for msg in ("WARN  no research file for alternative PLN", "WARN  research/gaps.md missing",
                    "WARN  features.md: F-ISS-02 draws on more than the reference but no landscape.md row adopts it"):
            self.assertIn(msg, r.stdout)


        no_reference = LEDGER.replace("| Reference ", "").replace("|---|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|")
        self.assertIn("landscape.md: the table has no column headed Reference",
                      run("check_spec.py", landscape(ledger=no_reference)).stdout)
        twice = LEDGER + "| L-004 | Templates again | — | C-PLN-01 | skip | | | no |\n"
        self.assertIn("C-PLN-01 is decided twice, in L-001 and L-004", run("check_spec.py", landscape(ledger=twice)).stdout)
        empty = {"iss-issues.md": "# ISS", "alt-pln-plane.md": "# Plane", "gaps.md": "# Gaps"}
        r = run("check_spec.py", landscape(rows=(("F-ISS-01", "ref"),), ledger=LEDGER_HEAD, research=empty))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_an_added_feature_can_be_dropped_without_a_departure(self):
        table = HEAD + ("| F-ISS-01 | ISS | Feature | Does it | MVP | J1 | | ref |\n"
                        "| F-ISS-02 | ISS | Feature | Does it | Drop | not worth it | | PLN |\n"
                        "| F-ISS-03 | ISS | Feature | Does it | Drop | not worth it | | ref |\n")
        ledger = LEDGER_HEAD + "| L-001 | all | — | C-PLN-01, C-PLN-02, C-OWN-01 | skip | | | not worth it |\n"
        root = landscape(ledger=ledger)
        (root / "docs" / "features.md").write_text(table, encoding="utf-8")
        out = run("check_spec.py", root).stdout
        self.assertNotIn("F-ISS-02 is Drop without", out)
        self.assertIn("F-ISS-03 is Drop without a → D-<nnn> link", out)

    def test_discover_waits_for_the_alternatives_and_the_gaps(self):
        root = landscape("init", research={"iss-issues.md": "# ISS"}, ledger=None)
        self.assertEqual(json.loads(run("progress.py", root).stdout)["pending"], ["alt:PLN", "gaps"])
        (root / "docs" / "research" / "alt-pln-plane.md").write_text(ALT, encoding="utf-8")
        (root / "docs" / "research" / "gaps.md").write_text(GAPS, encoding="utf-8")
        self.assertEqual(json.loads(run("progress.py", root).stdout)["pending"], ["screens"])

    def test_a_spec_widened_after_discovery_researches_then_decides(self):
        root = landscape(research={"iss-issues.md": "# ISS", "gaps.md": GAPS}, ledger=LEDGER_HEAD)
        p = json.loads(run("progress.py", root).stdout)
        self.assertEqual((p["next"], p["pending"]), ("discover", ["alt:PLN"]))
        (root / "docs" / "research" / "alt-pln-plane.md").write_text(ALT, encoding="utf-8")
        p = json.loads(run("progress.py", root).stdout)
        self.assertEqual((p["next"], p["pending"]), ("triage", ["C-OWN-01", "C-PLN-01", "C-PLN-02"]))
        (root / "docs" / "landscape.md").write_text(LEDGER, encoding="utf-8")
        self.assertEqual(json.loads(run("progress.py", root).stdout)["next"], "tech")
        early = landscape("discovered", research={"iss-issues.md": "# ISS"}, ledger=None)
        p = json.loads(run("progress.py", early).stdout)
        self.assertEqual((p["next"], p["pending"]), ("discover", ["alt:PLN", "gaps"]))

    def test_audit_adds_completeness_for_landscape_and_production(self):
        for cfg, parts in (({"breadth": "landscape", "alternatives": []}, 4), ({"goal": "production"}, 4), ({}, 3)):
            root = project(stage="tech", config=cfg, research={"iss-issues.md": "# ISS", "gaps.md": "# Gaps"}, files={
                "openapi.json": "{}", "schemas/issue.schema.json": "{}", "api.md": "x", "data-model.md": "x",
                "nfr.md": "x", "decisions/0001-stack.md": "- Status: Proposed"})
            p = json.loads(run("progress.py", root).stdout)
            self.assertEqual((p["next"], len(p["pending"]), "completeness" in p["pending"]), ("audit", parts, parts == 4), cfg)

    def test_the_features_stage_coverage_report_does_not_count_as_the_audits(self):
        files = {"openapi.json": "{}", "schemas/issue.schema.json": "{}", "api.md": "x", "data-model.md": "x", "nfr.md": "x",
                 "decisions/0001-stack.md": "- Status: Proposed", "audit/coverage.md": "coverage: 88% (7 of 8), important missing: 0\nmode: features\n"}
        root = project(stage="tech", files=files)
        self.assertIn("coverage", json.loads(run("progress.py", root).stdout)["pending"])
        (root / "docs" / "audit" / "coverage.md").write_text("coverage: 90% (9 of 10), important missing: 0\nmode: audit\n", encoding="utf-8")
        self.assertNotIn("coverage", json.loads(run("progress.py", root).stdout)["pending"])

    def test_verify_leaves_out_features_the_reference_lacks(self):
        stories = {f"{i}-x.md": story(i) for i in ("F-ISS-01", "F-ISS-02", "F-ISS-03")}
        root = landscape("tech", config={"reference": {"run": {"kind": "local", "start": "run"}}})
        for name, text in stories.items():
            (root / "docs" / "features" / name).write_text(text, encoding="utf-8")
        plan = json.loads(run("verify_report.py", root, "--plan", "--only", "F-ISS-01,F-ISS-02").stdout)
        self.assertEqual(plan["features"], {"F-ISS-01": ["F-ISS-01.AC1"]})
        self.assertEqual(plan["skipped"]["not-in-reference"], 1)
        loose = project(files={"features.md": HEAD + "| F-ISS-01 | ISS | Feature | Does it | MVP | J1 | | docs page 3 |\n"})
        self.assertEqual(json.loads(run("verify_report.py", loose, "--plan").stdout)["features"], {"F-ISS-01": ["F-ISS-01.AC1"]})
        (root / "docs" / "audit").mkdir()
        (root / "docs" / "audit" / "summary.md").write_text("done", encoding="utf-8")
        log = root / "docs" / "verify"
        log.mkdir()
        (log / "outcomes.jsonl").write_text(json.dumps({"criterion": "F-ISS-01.AC1", "outcome": "unrecordable",
                                                        "reason": "r"}) + "\n", encoding="utf-8")
        p = json.loads(run("progress.py", root).stdout)
        self.assertEqual((p["next"], p["pending"]), ("verify", ["report"]))
        run("verify_report.py", root)
        summary = (log / "summary.md").read_text(encoding="utf-8")
        self.assertIn("Not in the reference: 2 criteria", summary)
        self.assertIn("| MVP | 1 | 0 | 0% |", summary)

    def test_init_records_the_breadth(self):
        root = Path(tempfile.mkdtemp())
        run("init_spec.py", root, "--breadth", "landscape")
        self.assertEqual(json.loads((root / "docs/rspec.json").read_text(encoding="utf-8"))["breadth"], "landscape")
        plain = Path(tempfile.mkdtemp())
        run("init_spec.py", plain)
        self.assertEqual(json.loads((plain / "docs/rspec.json").read_text(encoding="utf-8"))["breadth"], "reference")
        self.assertEqual(run("init_spec.py", Path(tempfile.mkdtemp()), "--breadth", "wide").returncode, 2)

    def test_scorecard_counts_features_by_origin(self):
        out = run("scorecard.py", landscape()).stdout
        self.assertIn("origin: 1 from the reference, 1 from alternatives, 1 own design", out)


if __name__ == "__main__":
    unittest.main()
