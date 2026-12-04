# ADR-004 Exact playlist approval and recovery

**Recorded:** 25 November 2026 · **Owner:** Ayush Patel · **Status:** Implemented

**Requirements:** FR-5, FR-7, FR-8, DB, safety and security.

## Decision

Save a proposal before account changes. An HMAC-SHA-256 signature ties its exact
videos, order, title, privacy, action, owner and expiry to the stored content.
A separate human decision is required. Changed or expired proposals cannot use
earlier approval. The default approval window is 30 minutes.

Claim the approved action once in SQLite, check permission and API allowance, then
create and insert at most one write per second. Store progress after each success.
A repeated successful confirmation returns its recorded result without new writes.
An uncertain timeout is checked before retrying. Resume and undo each need their
own reviewed proposal. Undo targets only recorded FocusList-created playlists
for the same account within the retained 30-day history.

## Main risks and checks

| Risk | Protection |
| --- | --- |
| TM-01 Video text tries to approve an action | Treat remote text as data; require a separate human decision |
| TM-02 Proposal details are changed | Check stored content and signature before API calls |
| TM-03 Repeated confirmation | Claim once and return saved success on replay |
| TM-04 Wrong action or account | Bind action type and owner to the proposal |
| TM-05 Deleting another playlist | Check recorded ownership and require deletion approval |
| TM-06 API overspend | Reject over-budget work before calls; count attempts |
| TM-07 Uncertain timeout | Check remote progress instead of blindly repeating a write |
| TM-08 Secret or private-data leak | Keep tokens out of logs, test files and responses |

Selection enforces duration/language/item rules, then applies the requested study
order. An impossible target returns the nearest achievable result and unmet limits.

[Research: approval](../../brain/resources/confirmation-gate-and-action-lifecycle.md) ·
[Research: selection](../../brain/resources/playlist-constraints-and-duration-solver.md) ·
[Execution/security tests](../../tests/unit/test_c18_playlist_execution.py) ·
[Selection tests](../../tests/unit/test_curation_constraints_and_solver.py)
