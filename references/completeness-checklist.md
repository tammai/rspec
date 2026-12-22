# Completeness checklist

What a complete product needs, whatever its domain. The gap analyst walks it twice: at discovery, against the research, to put forward candidates; at the audit, against the finished spec, to find what is still missing. An item is covered when a feature, a criterion, an NFR or a stated decision answers it. An item that does not apply is skipped with a reason, never silently.

Scale it to the goal. `learn` and `personal-use`: sections 1–4, and from the rest only what the focus touches. `production`: every section.

## 1. Every role, start to finish
For each role in `domain.md` (or the research, before it exists):
- First use: how the role gets an account or access, and what it sees before there is any data.
- The core journey, with nothing assumed: every step has a feature.
- Leaving: sign out, leave a workspace or team, hand work over, close the account.
- What the role may not do, and what it sees when it tries.

## 2. Every entity, whole life
For each entity a user creates:
- Create, read, update and remove, or a stated reason one is absent.
- Remove means one of: delete for good, archive, or a trash with restore. Which one, and what happens to what points at it.
- Many at once: list, sort, filter, search, paginate; select and act in bulk where a user would have dozens.
- Getting it in and out: import, export, copy, move.
- Its history: who changed what and when, where users would ask.
- Two people at once: what happens on a concurrent edit.

## 3. Every screen, every state
- Empty, loading, partial, error, permission denied, not found, offline.
- Input: required, too long, wrong format, duplicate. The message says what to fix.
- An action that cannot be undone asks first or offers undo.
- Limits from `domain.md`: what the user sees on reaching one.

## 4. The product around the core loop
- Notifications: what triggers one, where it arrives, how to turn it off.
- Search across the product.
- Settings: personal, and for the workspace or organisation.
- Help where a user gets stuck: onboarding, hints in empty states.
- Keyboard and pointer both work for the core journey.

## 5. Accounts and trust (production)
- Sign up, sign in, sign out, password reset, email change, session list and revocation, lockout or rate limit.
- Roles and permissions enforced on the server for every operation.
- An audit trail for sensitive actions; export and deletion of a user's data.
- Invitations: send, accept, expire, revoke.
- Abuse: what a signed-up stranger can do to others (spam, enumeration, oversized uploads).

## 6. Operating it (production)
- Admin: see and manage users, lift a lock, see what the system is doing.
- Billing and plans, if it charges: upgrade, downgrade, failed payment, what a lapsed account keeps.
- Email and other outbound messages: bounces, unsubscribes.
- Background work: retried, visible when stuck, safe to run twice.
- Data: backup, restore, migration between versions.
- Integrations and API: keys, scopes, rate limits, webhooks with retries and signatures.

## 7. Everyone can use it (production)
- Accessibility: WCAG 2.2 AA for the core journey (keyboard, focus, contrast, names for controls).
- Languages, time zones, number and date formats, right-to-left where the users need it.
- Small screens, slow networks.

## 8. What the users of these products say
- The most repeated public complaints and requests about the reference and each alternative (forums, issue trackers, reviews), read as problems to solve, never as text to copy.
