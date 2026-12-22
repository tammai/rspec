# Discovery checklist

Use public, legitimate sources only. Prefer the most recent information: products change, and prior knowledge is a starting point, not the answer.

## Sources, in order of trust
1. **Official docs** (help center, docs site): the most precise description of behaviour.
2. **Changelog / release notes**: what exists now, what is new, what was renamed or removed. Read at least the last 12 months.
3. **Marketing feature pages and pricing page**: the module map and which features are plan-gated (enterprise-only features are usually Drop candidates).
4. **Public API reference** (REST/GraphQL schema, webhooks): the best source for entities, fields and relations.
5. **Open-source code** (if the product or its SDKs/apps are OSS): schema, migrations, client models. Check the licence first.
6. **Observed UI** (only if a browser tool is available and the user has an account): screens, states, empty states, keyboard shortcuts, error messages.
7. **Third-party reviews / tutorials**: only to fill gaps, mark as lower confidence.

## For each module, capture
- Screens and how they are reached (entry points, URLs/routes if visible).
- Primary user flows, step by step.
- Entities touched and their visible fields.
- States: empty, loading, error, permission-denied.
- Interaction details: keyboard shortcuts, drag and drop, inline edit, optimistic updates, realtime behaviour.
- Permissions: who can see / do what.
- Plan gating: which tier includes it.
- Recently added or changed features (with date).

## Reading the code (modernize track, or an open-source product in the rspec track)
Sources, in order of trust: the source code and its tests, the database schema and migrations, production metrics and analytics (usage per feature), internal docs and tickets, then the running product.
For each module also capture:
- Entry points: routes and endpoints, background jobs and schedules, queue consumers, webhooks, CLI commands.
- Data: tables and columns it owns, files and buckets, caches; rough volumes.
- Integrations: third-party APIs, SSO, payments, email, with how they are configured.
- Behaviour that only the code shows: validation rules, permission checks, side effects, edge-case handling.
- Tech debt and risks: dead code, duplicated logic, missing tests, security issues, outdated dependencies.
- Usage: whether the feature is still used (analytics, logs); unused features are Drop candidates.
- Open-source product: also note editions and feature flags (community vs enterprise directories), so the feature list says which edition each feature belongs to.

## Alternatives (a landscape spec)
An alternative is researched after the reference's modules, against their research files, so it records only what the reference lacks or does differently. Use the same sources in the same order of trust, for that product. Add two things the reference research does not have: its technical approach (for the ADRs' alternatives) and what its own users complain about. See synthesis.md.

## Confidence tags
Tag every factual line:
- `[docs]` stated in official docs or changelog
- `[api]` stated in the product's public API schema or API reference (a GraphQL schema, an OpenAPI file, an SDK's types): entities, fields, enums, required-ness and documented limits. Prefer it over `[inferred]` for any data fact
- `[observed]` seen in the running product
- `[inferred]` deduced, not confirmed. Say from what. A claim that something does not exist is `[inferred]` unless it names where it was searched (writing-rules.md)
- `[3p]` from a third-party source
- `[code]` read in the product's source (modernize, or `code: true` in the rspec track); add `path:line`, and for an open-source repo the commit it was read at (`repo@abc1234 path:line`)

In a landscape spec the tags keep their meaning for whichever product the Sources name: `[docs]` on a fact about an alternative means that alternative's official docs. A published standard (WCAG, an RFC, OWASP ASVS) is `[3p]`.

Every research file ends with a **Sources** list (title + URL + date accessed).

## Technical signals (for /rspec:tech)
- API style (REST, GraphQL, RPC), pagination, filtering, auth scheme.
- Realtime transport (WebSocket, SSE, polling) and what updates live.
- Offline / local-first behaviour, optimistic UI, conflict handling.
- File upload, search, notifications delivery (in-app, email, push).
- Public statements by the vendor about their architecture (engineering blog, talks).
