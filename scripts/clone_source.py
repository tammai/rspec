#!/usr/bin/env python3
"""Clone an open-source product's repository to read its code, and print the commit to pin.

Usage: clone_source.py <repository URL> <folder>
Clones the default branch without history into <folder>, which must be outside the spec's project; a folder that
already holds a checkout is kept as it is. Prints JSON: checkout (absolute path), commit, cloned (false when the
checkout was already there). One command, so a session that may run only python3 can clone and pin in one step.
"""
import json, shutil, subprocess, sys
from pathlib import Path
from rspec_lib import help_if_asked


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    help_if_asked(__doc__)
    args = sys.argv[1:]
    if len(args) != 2 or any(a.startswith("-") for a in args):
        print(__doc__.strip()); sys.exit(2)
    url, folder = args[0], Path(args[1]).resolve()
    if not shutil.which("git"):
        sys.exit("ERROR git is not installed; read the code on the repository's web view instead")
    cloned = False
    if not (folder / ".git").exists():
        if folder.exists() and any(folder.iterdir()):
            sys.exit(f"ERROR {folder} exists and is not a git checkout; name an empty or new folder")
        r = git("clone", "--depth", "1", url, str(folder))
        if r.returncode != 0:
            sys.exit(f"ERROR git clone failed: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.returncode}")
        cloned = True
    r = git("-C", str(folder), "rev-parse", "HEAD")
    if r.returncode != 0:
        sys.exit(f"ERROR {folder} has no commit to pin: {r.stderr.strip()}")
    print(json.dumps({"checkout": str(folder), "commit": r.stdout.strip(), "cloned": cloned}, indent=2))


if __name__ == "__main__":
    main()
