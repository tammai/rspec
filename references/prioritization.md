# Prioritisation: MVP / Later / Drop

Decide against `goal` and `focus` in `<spec>/rspec.json`, not against the original product's importance.

## MVP
A feature is MVP if **any** of these hold:
- Without it the core loop does not work (e.g. for an issue tracker: create, view, update, list issues).
- It is the thing that gives the product its identity (e.g. keyboard-first command menu for Linear).
- It is explicitly in `focus` (the part the user wants to learn).
- It is a hard dependency of another MVP feature (auth before roles, teams before team-scoped IDs).

MVP decides what is built first (release 1), not what is specified: with `scope` `full` (the default) every MVP and Later feature gets a story and contracts. Keep the MVP small: aim for something one person can build in a few weeks. If the MVP list exceeds ~25 features, propose cuts.

## Later
Useful, fits the product, but the core loop works without it. Typical: advanced filters, templates, integrations, analytics, mobile, email/push notifications.

## Drop
- Enterprise or compliance features (SSO/SAML, SCIM, audit export, data residency) unless in `focus`.
- Features that only make sense at scale or with a sales team.
- Third-party-dependent features with no learning value for the user.
- Anything that would require copying protected content (brand assets, proprietary datasets).

## Modernize track
The labels keep their names but mean: **MVP** = must work in the new system before cutover (parity); **Later** = rebuilt after cutover; **Drop** = retired, with a reason (unused per analytics, superseded, replaced by another feature). Default to MVP for anything users rely on today: a missing feature at cutover is a regression. Retiring a used feature is a product decision; flag it for the user.

## Landscape specs
Origin does not decide priority. A feature adopted from an alternative or designed for the rebuild is MVP by the same four tests above, and usually Later: the reference's core loop works without it. Count it against the same MVP size. Whether a candidate becomes a feature at all is decided first, in `landscape.md` (synthesis.md).

## Goal adjustments
- `goal = production`: the rebuild will serve real users. MVP also includes what they need to trust it: account security (password reset, lockout, sessions), roles and permissions, an audit trail for sensitive actions, data export and account deletion, and notifications the core loop relies on. SSO/SAML, SCIM and data residency stay Later unless the target customers need them or they are in `focus`. Drop features only for scope, never to skip security or privacy.
- `goal = personal-use`: favour features the user will actually use daily; drop collaboration features if they will use it alone.
- `goal = learn`: favour features that exercise the `focus` areas, even if they are not the most used ones.

Always write a one-line reason for every Drop and for any MVP that is not obviously core.

Drop is a recorded decision, not a deletion: "outside the focus" is a valid reason. A dropped feature keeps its row and research, and `/rspec:features triage` brings it back as Later or MVP at any stage, writing only its story, contracts and slice, without rerunning the pipeline.
