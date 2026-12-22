import json, subprocess, unittest, tempfile
from pathlib import Path
from helpers import project, run, story

class InitSpec(unittest.TestCase):
    def test_monorepo_is_detected_and_spec_goes_to_docs_specs(self):
        root = Path(tempfile.mkdtemp())
        (root / ".sdlc").mkdir()
        (root / ".sdlc" / "config.json").write_text(json.dumps({"packages": [{"name": "web", "path": "apps/web"}]}))
        r = run("init_spec.py", root, "--name", "Acme Tracker")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cfg = json.loads((root / "docs/specs/acme-tracker/rspec.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["paths"]["contracts"], "packages/api-contract/v1")
        self.assertTrue((root / "packages/api-contract/v1/schemas").is_dir())
        self.assertTrue((root / "docs/specs/acme-tracker/CHANGELOG.md").exists())

    def test_name_sets_working_name(self):
        root = Path(tempfile.mkdtemp())
        run("init_spec.py", root, "--name", "Acme Tracker")
        cfg = json.loads((root / "docs/rspec.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["working_name"], "Acme Tracker")

    def test_single_repo_keeps_docs(self):
        root = Path(tempfile.mkdtemp())
        r = run("init_spec.py", root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cfg = json.loads((root / "docs/rspec.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["paths"]["spec"], "docs")
        self.assertTrue((root / "CHANGELOG.md").exists())

    def test_gitattributes_keeps_lock_lf(self):
        fresh = Path(tempfile.mkdtemp())
        run("init_spec.py", fresh)
        self.assertEqual((fresh / ".gitattributes").read_bytes(), b"docs/criteria.lock.json text eol=lf\n")
        root = Path(tempfile.mkdtemp())
        (root / ".gitattributes").write_bytes(b"*.png binary\n")
        first = run("init_spec.py", root)
        r = run("init_spec.py", root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(".gitattributes", json.loads(r.stdout)["kept"] + json.loads(first.stdout)["updated"])
        self.assertEqual((root / ".gitattributes").read_bytes(),
                         b"*.png binary\ndocs/criteria.lock.json text eol=lf\n")

class CloneSource(unittest.TestCase):
    def test_clones_once_and_prints_the_commit_to_pin(self):
        origin, target = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()) / "code"
        git = ["git", "-C", str(origin), "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(git + ["init", "-q"], check=True)
        (origin / "app.py").write_text("print(1)\n", encoding="utf-8")
        subprocess.run(git + ["add", "."], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "first"], check=True)
        head = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        first = json.loads(run("clone_source.py", origin.as_uri(), target).stdout)
        self.assertEqual((first["commit"], first["cloned"], Path(first["checkout"])), (head, True, target.resolve()))
        self.assertTrue((target / "app.py").exists())
        again = json.loads(run("clone_source.py", origin.as_uri(), target).stdout)
        self.assertEqual((again["commit"], again["cloned"]), (head, False))

    def test_a_failed_clone_or_a_used_folder_is_one_error_line(self):
        used = Path(tempfile.mkdtemp())
        (used / "notes.txt").write_text("x", encoding="utf-8")
        for args in ([Path(tempfile.mkdtemp()).as_uri(), Path(tempfile.mkdtemp()) / "code"], ["https://example.invalid/x", used], ["only-one"]):
            r = run("clone_source.py", *args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertNotIn("Traceback", r.stderr)
        self.assertEqual([p.name for p in used.iterdir()], ["notes.txt"])


class Help(unittest.TestCase):
    def test_asking_any_script_for_help_runs_nothing(self):
        scripts = sorted(p.name for p in (Path(__file__).resolve().parent.parent / "scripts").glob("*.py")
                         if "def main" in p.read_text(encoding="utf-8"))
        self.assertGreater(len(scripts), 10)
        root = project(stories={"F-ISS-01-a.md": story("F-ISS-01")})
        before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        for name in scripts:
            for flag in ("--help", "-h"):
                r = run(name, root, flag)
                self.assertEqual(r.returncode, 0, name + r.stdout + r.stderr)
                self.assertIn(name, r.stdout, name)
        self.assertEqual({p: p.read_bytes() for p in root.rglob("*") if p.is_file()}, before)


class Arguments(unittest.TestCase):
    def test_help_and_unknown_options_create_nothing(self):
        for args, code in ((["--help"], 0), (["-h"], 0), (["--bredth", "landscape"], 2), (["--dry-run"], 2)):
            root = Path(tempfile.mkdtemp())
            r = run("init_spec.py", root, *args)
            self.assertEqual(r.returncode, code, args)
            self.assertEqual(list(root.iterdir()), [], args)
        self.assertIn("Usage: init_spec.py", run("init_spec.py", "--help").stdout)


if __name__ == "__main__":
    unittest.main()
