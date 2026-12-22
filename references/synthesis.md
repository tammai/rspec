# Synthesis: deciding what a landscape spec adopts

A landscape spec (`breadth: landscape` in `rspec.json`) is still one product. The reference gives it its shape: the module map, the core journey and the behaviour a user already expects. Alternatives and the gap analysis put forward candidates (`C-PLN-03`, `C-OWN-02`); `<spec>/landscape.md` records one decision for each. Breadth is in what gets considered, not in what gets built.

## Where candidates come from
1. **The reference**: every feature it has. No candidate ID; its features carry Origin `ref`.
2. **Alternatives** (`research/alt-<code>-<name>.md`): other products and open-source projects that solve the same problem. Each lists only what the reference lacks or does differently.
3. **The rebuild's own design** (`research/gaps.md`): what a complete product of this kind needs and no surveyed product settles, worked out from `completeness-checklist.md`, published standards and what users complain about.

## One row per capability
Candidates from different sources that describe the same capability share one landscape row, so the options sit side by side. A row is about one capability a user would name, the same size as a feature (prioritization.md).

## Adopt or skip
Adopt a candidate when most of these hold; skip it otherwise, and say which one decided:
- **It serves the goal and the focus.** It removes a step from the core journey, serves a `focus` area, or (goal `production`) is something real users need before they can rely on the product.
- **The evidence is strong.** Several products converged on it, a standard requires it, or users of the reference ask for it in public. One product having it is weak evidence; a vendor's own marketing claim is none.
- **It fits.** It works with the reference's concepts and data model as they are. A candidate that needs a second model for something the spec already models (two permission systems, two ways to group work) is skipped, or it replaces the existing one outright as a departure. Never keep both.
- **It is worth its cost.** A candidate that adds an entity, an integration or a background job costs more than one that adds a field or a view. Prefer the cheapest candidate that solves the problem.
- **Nothing forbids it.** No candidate is adopted that needs another product's protected content, a patented mechanism the source names as such, or data the rebuild has no right to (legal-notes.md).

When two candidates solve the same problem, pick one. Prefer the approach with the better evidence, then the simpler one. Write the loser's ID in the same row, so the decision covers it.

## What a decision changes
- **Adopt, the reference lacks it**: a new features.md row with Origin naming what it follows (`PLN`, `own`). It is an addition, not a departure.
- **Adopt, replacing what the reference does**: the feature's Origin lists both (`ref, PLN`), and the change is a departure (contracts C5): a `D-<nnn>` entry of kind `deliberate-change`, decided by the user, linked at the end of the row's Why.
- **Skip**: no feature row. The landscape row and its Why are the record. A later `/rspec:features triage` can turn it into an adopt.

MVP, Later and Drop are decided afterwards and separately (prioritization.md): adopting a candidate says the product should have it, not that it is built first. An adopted candidate is MVP only when the core journey needs it.

## Evidence and tags
A tag says what kind of source states the result; the story's Sources say which product. `[docs]`, `[api]`, `[code]` and `[observed]` on a criterion of an adopted feature mean that alternative's official docs, API, code or running product. A criterion the rebuild designs itself is `[inferred]`, or `[3p]` when a published standard states the result (cite the clause). Neither can be proved against the reference: `/rspec:verify` leaves out features whose Origin has no `ref`.

## Limits
- At most 6 alternatives, and at most about 40 candidates adopted: a spec that adopts everything describes no product. When more than a third of the features in scope come from outside the reference, say so at the approval gate.
- Nothing is copied from any product, whatever its licence. Each product's ideas are described in the spec's own words, and the rebuild's name, look and wording are its own.
