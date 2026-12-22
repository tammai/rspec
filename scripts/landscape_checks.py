"""Checks for a spec that draws on more than the reference product (`breadth: landscape` in rspec.json):
the alternatives surveyed, each feature's Origin, and landscape.md, the ledger with one decision per candidate."""
import re
from rspec_lib import BREADTHS, ORIGIN_BUILTIN, CANDIDATE_RE, alternative_codes, origins, md_table, table_cells

CODE = re.compile(r"[A-Z]{2,4}")
RESERVED = ("REF", "OWN")
MAX_ALTERNATIVES = 6
CANDIDATE_ID = re.compile(r"C-([A-Z]{2,4})-\d{2,3}")
FEATURE = re.compile(r"\bF-[A-Z]{2,4}-\d{2,3}\b")
LEDGER_COLUMNS = ("ID", "Reference", "Candidates", "Decision", "Follows", "Features", "Why")
ABSENT = ("", "—", "–", "-", "none", "n/a", "no")  # the Reference cell of a capability the reference product lacks
DEPARTURE_LINK = re.compile(r"→\s*D-\d{3,}\s*$")


def read(path, E):
    """The file's text; an error line and "" when it cannot be read as UTF-8."""
    try:
        return path.read_text(encoding="utf-8-sig")
    except (UnicodeDecodeError, OSError) as e:
        E(f"{path.name}: cannot be read as UTF-8 text ({type(e).__name__})")
        return ""


def alt_files(docs):
    """Every alternative's research file: research/alt-*.md, whatever the case of its name."""
    return sorted(p for p in (docs / "research").glob("*.md") if p.name.lower().startswith("alt-"))


def alt_research(docs, code):
    """The research files of one alternative: research/alt-<code>-<slug>.md."""
    return [p for p in alt_files(docs) if p.name.lower().startswith(f"alt-{code.lower()}-")]


def check_alternatives(cfg, module_codes, E, W):
    breadth = cfg.get("breadth")
    if breadth not in (None,) + BREADTHS:
        E(f"rspec.json: breadth {breadth!r} must be 'reference' or 'landscape'")
    if breadth == "landscape" and "ALT" in module_codes:
        E("rspec.json: module code ALT is not allowed in a landscape spec; research/alt-*.md are the alternatives' files")
    alts = cfg.get("alternatives")
    if alts is None:
        return
    if not isinstance(alts, list):
        E("rspec.json: alternatives must be a list of {code, name, kind, sources}")
        return
    if alts and breadth != "landscape":
        W("rspec.json: alternatives are listed but breadth is not 'landscape', so nothing reads them")
    if len(alts) > MAX_ALTERNATIVES:
        E(f"rspec.json: {len(alts)} alternatives; survey at most {MAX_ALTERNATIVES} (synthesis.md)")
    seen = set()
    for n, a in enumerate(alts, 1):
        if not isinstance(a, dict):
            E(f"rspec.json: alternatives entry {n} must be an object")
            continue
        code, name = a.get("code"), a.get("name") or f"entry {n}"
        if not isinstance(code, str) or not CODE.fullmatch(code):
            E(f"rspec.json: alternative '{name}': code {code!r} must be 2-4 uppercase letters")
            continue
        if code in RESERVED:
            E(f"rspec.json: alternative '{name}': code {code} is reserved (REF is the reference, OWN the rebuild's own design)")
        if code in module_codes:
            E(f"rspec.json: alternative '{name}': code {code} is also a module code; candidate IDs (C-{code}-01) "
              f"would read like that module's")
        if code in seen:
            E(f"rspec.json: duplicate alternative code {code}")
        seen.add(code)
        if not a.get("name"):
            E(f"rspec.json: alternative {code} has no name")
        if a.get("kind") not in ("product", "oss"):
            E(f"rspec.json: alternative {code}: kind {a.get('kind')!r} must be 'product' or 'oss'")
        src = a.get("sources") if isinstance(a.get("sources"), dict) else {}
        if a.get("code_read") and not (src.get("repo") and src.get("commit")):
            E(f"rspec.json: alternative {code}: reading its code needs sources.repo and the pinned sources.commit")


def candidates(docs, cfg, E):
    """{candidate ID: research file name} for every C- row of research/alt-*.md and research/gaps.md."""
    known = alternative_codes(cfg)
    files = []
    for p in alt_files(docs):
        owner = next((c for c in known if p.name.lower().startswith(f"alt-{c.lower()}-")), None)
        if owner is None:
            E(f"research/{p.name}: matches no alternative in rspec.json (alt-<code>-<name>.md); list the alternative "
              "again, or delete the file and its candidates' landscape.md rows")
        else:
            files.append((p, owner))
    if (docs / "research" / "gaps.md").exists():
        files.append((docs / "research" / "gaps.md", "OWN"))
    found = {}
    for p, owner in files:
        for line in read(p, E).splitlines():
            if not line.lstrip().startswith("|"):
                continue
            cell = table_cells(line.lstrip())[0]
            if not re.match(r"[*`_\s]*C-", cell, re.I):
                continue
            m = CANDIDATE_ID.fullmatch(cell)
            if not m:
                E(f"research/{p.name}: candidate ID '{cell}' must be written plain, as C-{owner}-<nn>")
            elif m.group(1) != owner:
                E(f"research/{p.name}: {cell} must be C-{owner}-<nn>; this file holds "
                  + ("the rebuild's own candidates" if owner == "OWN" else f"the candidates of alternative {owner}"))
            elif cell in found:
                E(f"research/{p.name}: {cell} is listed twice; candidate IDs are never reused")
            else:
                found[cell] = p.name
    return found


def ledger_rows(docs, E):
    """The decision rows of landscape.md as dicts keyed by header; [] when the file is absent."""
    path = docs / "landscape.md"
    return md_table(read(path, E), "L-") if path.exists() else []


def undecided(docs, found, E=lambda m: None):
    """Candidate IDs that no row of landscape.md names, in ID order."""
    decided = {c for row in ledger_rows(docs, E) if row.get("Decision", "").lower() in ("adopt", "skip")
               for c in CANDIDATE_RE.findall(row.get("Candidates", ""))}
    return sorted(set(found) - decided)


def check_landscape(docs, cfg, module_codes, feats, scoped, si, E, W):
    """Everything above, by stage. `feats` is {feature ID: priority}; `si` the stage index."""
    check_alternatives(cfg, module_codes, E, W)
    codes = alternative_codes(cfg)
    tokens = set(ORIGIN_BUILTIN) | set(codes)
    origin = origins(docs)
    for fid, toks in origin.items():
        bad = [t for t in toks if t not in tokens]
        if bad:
            E(f"features.md: {fid} Origin '{', '.join(bad)}' must be ref, own or an alternative's code "
              f"({', '.join(codes) or 'none listed in rspec.json'})")
    if cfg.get("breadth") != "landscape":
        return
    if si >= 1:
        if not codes:
            W("breadth is landscape but rspec.json lists no usable alternatives; /rspec:init finds them")
        for c in codes:
            if not alt_research(docs, c):
                W(f"no research file for alternative {c} in research/ (alt-{c.lower()}-<name>.md)")
        if not (docs / "research" / "gaps.md").exists():
            W("research/gaps.md missing: the rebuild's own candidates (C-OWN-<nn>) were never worked out; run /rspec:discover")
    found = candidates(docs, cfg, E)
    path = docs / "landscape.md"
    # Once the ledger exists it is checked at any stage: the user approves it before the stage moves on.
    if path.exists() or si >= 2:
        for fid in scoped:
            if not origin.get(fid):
                E(f"features.md: {feats.get(fid)} {fid} has no Origin (ref, an alternative's code or own)")
    if not path.exists():
        if si >= 2:
            E("landscape.md missing: a landscape spec records one decision per candidate there; run /rspec:features")
        return
    rows = ledger_rows(docs, E)
    if not rows and found:
        E("landscape.md: no decision rows (L-001, …) under a header row starting | ID |")
        return
    missing = [c for c in LEDGER_COLUMNS if rows and c not in rows[0]]
    if missing:
        E(f"landscape.md: the table has no column headed {', '.join(missing)}; use the headers of templates/landscape.md")
        return
    named, seen, decided = set(), set(), {}
    for row in rows:
        lid = row["ID"]
        if not re.fullmatch(r"L-\d{3,}", lid):
            E(f"landscape.md: row ID '{lid}' must be L-<nnn>")
        if lid in seen:
            E(f"landscape.md: {lid} is listed twice")
        seen.add(lid)
        for c in CANDIDATE_RE.findall(row["Candidates"]):
            if c not in found:
                E(f"landscape.md: {lid} names {c}, which no research file lists")
            if c in decided:
                E(f"landscape.md: {c} is decided twice, in {decided[c]} and {lid}; one row per capability")
            decided[c] = lid
        decision, why = row["Decision"].lower(), row["Why"]
        if decision == "skip":
            if not why:
                E(f"landscape.md: {lid} is skipped without a Why")
            if FEATURE.search(row["Features"]):
                W(f"landscape.md: {lid} is skipped but names a feature; a skipped capability has no feature row, "
                  "so make it adopt or empty the Features cell")
            continue
        if decision != "adopt":
            E(f"landscape.md: {lid} Decision '{row['Decision']}' must be adopt or skip")
            continue
        follows, fids = row["Follows"], FEATURE.findall(row["Features"])
        if follows not in tokens:
            E(f"landscape.md: {lid} Follows '{follows}' must be ref, own or an alternative's code")
        if not fids:
            E(f"landscape.md: {lid} is adopted but names no feature ID")
        for fid in fids:
            named.add(fid)
            if fid not in feats:
                E(f"landscape.md: {lid} names {fid}, which is not in features.md")
            elif feats[fid] == "Drop":
                E(f"landscape.md: {lid} adopts {fid}, which is Drop; make the row skip or triage the feature")
            elif follows in tokens and follows not in origin.get(fid, []):
                E(f"landscape.md: {lid} follows {follows} but the Origin of {fid} does not list it")
        if follows != "ref" and row["Reference"].strip().lower() not in ABSENT and not DEPARTURE_LINK.search(why):
            (E if si >= 5 else W)(f"landscape.md: {lid} follows {follows} where the reference has its own behaviour; "
                                  "that is a departure: end its Why with → D-<nnn> (contracts C5)")
    for c in sorted(set(found) - set(decided)):
        E(f"landscape.md: {c} (research/{found[c]}) has no decision; adopt it into a feature or skip it with a reason")
    for fid in scoped:
        if any(t != "ref" for t in origin.get(fid, [])) and fid not in named:
            W(f"features.md: {fid} draws on more than the reference but no landscape.md row adopts it")
