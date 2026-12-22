---
name: init
description: >
  This skill should be used when the user runs /rspec:init or asks to start a
  reverse spec / rebuild of a named product ("start rebuilding Linear",
  "init spec for Trello"), or of a kind of product ("spec the best open-source help desk").
  Sets the goal, learning focus, breadth (the one product, or a landscape of it and its
  alternatives) and official sources, and creates the spec skeleton (single repo or sdlc
  monorepo layout). Also adds alternatives to an existing spec ("also look at Plane").
argument-hint: <product name or kind of product>
metadata:
  version: "0.16.0"
---

# /rspec:init

Product: `$ARGUMENTS`

1. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/progress.py .`. If it reports a stage, a spec already exists: show its product and stage and ask whether to continue that spec or start over. Never overwrite silently.
2. Track: `rspec` (default) or `modernize`, as passed by `/rspec:pipeline` or asked here. For **modernize**, collect instead of the rspec-only items below: the source repo paths or URLs (clone URLs into a sibling folder only with the user's OK), the current stack, the target stack, why modernize (drivers: cost, performance, hiring, security, end of life), the strategy (`rewrite` by default; `strangler` or `refactor` on request), and where usage data lives (analytics, logs) if any. `working_name` is the product's own name; `goal` is `production` unless the user says otherwise. Sources are the code first, then internal docs.
3. Collect (under autopilot, take every answer from the autopilot rules and ask nothing), asking only for what is missing (use AskUserQuestion, one round):
   - `goal`: `learn`, `personal-use`, or `production` (the rebuild will serve real users: adds a threat model, verified NFRs and a production-readiness checklist; also ask who the users are and the expected scale, and record them in `focus`)
   - `focus`: the parts the user most wants to learn or needs (free text, may be empty)
   - `working_name`: a name for the rebuild that is not the original brand (suggest one)
   - `lang`: language of the docs (default: the language the user is writing in)
   - `breadth`: `landscape` (recommended for the rspec track: the spec starts from this product, then also takes the best of its alternatives and of its own design, each decided in `landscape.md`; read `${CLAUDE_PLUGIN_ROOT}/references/synthesis.md`) or `reference` (this one product, faithfully: the default for modernize, for a rebuild that must match the original, such as one driven by product-rebuild, and for a quick spec). Say that landscape costs roughly one more research agent per alternative plus one, and adds decisions to the features approval.
   - `scope`: `full` (default: a story and contracts for every feature except Drop; MVP only decides what is built first) or `mvp` (MVP features only, for a quick spec)
   - `deploy`: where the rebuild will run (e.g. Cloudflare Workers, Vercel, Netlify, AWS, a VPS or Docker host, mobile app stores, desktop, local only). Ask it even when the stack is undecided: the target constrains the stack (a Workers runtime has no Node filesystem or long-lived processes and favours frameworks with a Workers adapter; a static host needs a separate API). Record the answer and any limits the user names (budget, region, existing account).
   - `stack`: target stack if already decided (optional; a preference the stack ADR weighs against `deploy`)
   - layout: if the repo is an sdlc monorepo (`.sdlc/config.json` lists packages, or `packages/api-contract/` or `apps/` exists), say the spec will go to `docs/specs/<working-name>/`, the API contract to `packages/api-contract/v1/` and ADRs to `docs/adr/`, and confirm. Otherwise the spec goes in `docs/`.
4. rspec track: find official sources with WebSearch: product site, docs/help center, changelog, public API reference, and any official open-source repo. For the API, look for a machine-readable schema (a public GraphQL schema or its introspection file in the vendor's SDK repo, an OpenAPI file, typed SDK sources) and record its URL in `sources.api`: it is the best public evidence for entities, fields and limits. Record URLs, not content. If the user may later record tests against the hosted product (`/rspec:verify`, kind `url`), say now that it is read-only and bound by the product's terms (legal-notes.md, Recording against a reference). If the product is open source, recommend reading its code too (the most precise source for behaviour, data model and API): with the user's OK, run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/clone_source.py <repository URL> <a sibling folder outside this project>` as a command of its own: it clones the code and prints the commit to pin (a headless session may run only that, not `git` commands chained after a clone). Set `code: true`, `sources.repo`, `sources.commit` and `sources.license` (for reference). When it fails, read the code on the repository's web view at one named commit and say so in the reply (autopilot: log it). The code is read to learn from, never copied (see legal-notes.md).
4a. **Alternatives** (`breadth` `landscape`). When the request names a kind of product and no product ("the best open-source help desk"), first search for the products of that kind, propose the one to use as the reference (the most complete, best documented one; say why) and ask the user to confirm it: it becomes `product`. Then find the alternatives with WebSearch: the direct competitors users compare the reference with, and the open-source projects that solve the same problem. Propose 3–5 (never more than 6), each with one line on what it is likely to add that the reference lacks; prefer ones that differ from each other (a different audience, a different architecture, open source next to hosted) over five near-copies. Ask the user to confirm, drop or add (one AskUserQuestion; autopilot: `alternatives` in the rules file is the list to use, or `"auto"` to take your proposal, capped at `alternatives_max`). Step 6 records each in `rspec.json` → `alternatives` as `{"code": "<2–4 uppercase letters, not a module code, not REF or OWN>", "name", "kind": "product" | "oss", "why", "sources": {"site", "docs", "changelog", "api", "repo", "license"}}`. For an open-source alternative, offer to read its code as in step 4: with the user's OK clone it with `clone_source.py` into a sibling folder, and set `"code_read": true`, `sources.commit` and `sources.checkout` (the local path, so a later session finds it) from what it prints. The legal notes apply to every product listed.
5. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/init_spec.py . --name "<working_name>" --breadth <breadth>` (add `--layout single` or `--layout monorepo` to override detection; modernize: add `--track modernize --strategy <strategy>`). It prints the `paths` it used; from now on `<spec>`, `<contracts>`, `<decisions>` and `<changelog>` mean those paths.
6. Fill `<spec>/rspec.json` (product, track, scope, breadth and alternatives, deploy, strategy and source repos for modernize, working_name, goal, focus, lang, stack, sources, `modules: []`, `stage: "init"`, `updated`: today) and `<spec>/README.md` (replace placeholders; keep the disclaimer).
7. Add `- Started reverse spec of <product>` to `<changelog>`.
8. Reply with a short summary and the next step: `/rspec:discover`.

## Widening an existing spec

"Also look at Plane", or turning a `reference` spec into a landscape after the fact: set `breadth` to `landscape` in `<spec>/rspec.json`, add the alternatives as in step 4a (keep the ones already listed and their codes), and add `Origin` as the last column of the `features.md` table (the other columns are read by position) with `ref` on every existing row. A module with code `ALT` must be renamed first: `research/alt-*.md` are the alternatives' files. Then hand over to `/rspec:discover landscape`, which researches only what is new. Nothing already written is redone.
