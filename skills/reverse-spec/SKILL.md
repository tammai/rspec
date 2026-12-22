---
name: reverse-spec
description: >
  This skill should be used when the user wants to recreate, clone, rebuild or
  reverse-engineer an existing app or product for personal use or for learning,
  wants to document the features and technical requirements of an existing
  product, or says things like "recreate app X", "clone X to learn", "remake
  product X", "write a reverse spec for X", "reverse spec", "rebuild Linear/Notion/Trello", or wants to modernize
  their own product ("modernize our legacy app", "rewrite our app on a new stack"), or wants a spec for
  the best product of a kind, drawing on several products and open-source projects ("spec the best
  help desk", "what would a better Trello look like", "compare Linear and Plane and spec the best of both").
  It explains the rspec pipeline and routes to the right /rspec command based on
  the current state in <spec>/rspec.json.
metadata:
  version: "0.16.0"
---

# Reverse spec pipeline

Produce an original specification of an existing product, written in the project's own words, that is good enough to rebuild a scoped version of it.

## Breadth

`breadth` in `rspec.json` says what the spec draws on:
- `reference`: the one product, faithfully. The spec is as good as that product.
- `landscape`: the same product as the starting shape, plus what its alternatives (other products, open-source projects) do that it lacks or does worse, plus what a complete product of this kind needs that none of them settles. Discovery researches each alternative and the gaps as candidates (`C-PLN-03`, `C-OWN-02`); the features stage decides every candidate in `<spec>/landscape.md` (adopt or skip, with a reason) and the user approves; each feature records its Origin. `check_spec.py` fails while a candidate has no decision. See `${CLAUDE_PLUGIN_ROOT}/references/synthesis.md`.

A spec without `breadth` is `reference`. `/rspec:init` widens an existing one.

## Stages

| Stage in `<spec>/rspec.json` | Done by | Next command |
|---|---|---|
| (no <spec>/rspec.json) | | `/rspec:init <product>` |
| `init` | init | `/rspec:discover` (landscape: also the alternatives and the gaps) |
| `discovered` | discover | `/rspec:features` (landscape: also decides every candidate in `landscape.md`) |
| `features-approved` | features, after user approval | `/rspec:stories` |
| `stories` | stories | `/rspec:tech` |
| `tech` | tech | `/rspec:audit`, then `/rspec:verify` (optional: records against the running product), then `/rspec:handoff` |
| `handoff` | handoff, after ADR approval | build from `<spec>/build-plan.md`; re-run `/rspec:check` after spec edits |

## Routing

0. If the user wants to rebuild one marketing site or landing page with the same look and feel, not a whole product, hand over to `/rspec:site <url>`.
1. If the user wants the whole spec done in one go, hand over to `/rspec:pipeline`.
2. Look for `<spec>/rspec.json` in the current project.
3. If absent, propose `/rspec:init <product>`; if the user already named the product and goal, start the init workflow directly.
4. If present, report product, stage and counts (run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_spec.py .`), then propose the next command from the table.
5. Never skip the approval gates: features before stories, ADRs before handoff.

## Rules that apply at every stage

- Paths: `<spec>`, `<contracts>`, `<decisions>` and `<changelog>` are the folders in `paths` of `rspec.json`, printed by `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/progress.py .`. Single repo: `docs/`, `docs/`, `docs/decisions/`, `CHANGELOG.md`. sdlc monorepo: `docs/specs/<name>/`, `packages/api-contract/v1/`, `docs/adr/`, `docs/specs/<name>/CHANGELOG.md`. Pass these paths to every subagent.

- The plugin's scripts are run with `python3`; if that command is not found (common on Windows), use `python` instead.

- Read `${CLAUDE_PLUGIN_ROOT}/references/writing-rules.md` and `${CLAUDE_PLUGIN_ROOT}/references/legal-notes.md` before writing any spec file.
- Prefer current sources over prior knowledge; products change.
- Parallel work happens only in `discover`, `stories` and `tech`, through the plugin's subagents. Launch all subagents of one batch in a **single message** so they run concurrently. Subagents cannot launch further subagents.
- Each subagent owns exactly one module or area and writes only its own files. The main session merges.
- Update `stage` and `updated` in `<spec>/rspec.json` at the end of each command, and add a line to `<changelog>` under `[Unreleased]`.
