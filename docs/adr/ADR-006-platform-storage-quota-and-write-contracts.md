# ADR-006 Local storage and API allowance

**Recorded:** 27 November 2026 · **Owner:** Aangir Doshi · **Status:** Implemented

**Requirements:** FR-7, FR-9–FR-11, DB, privacy and API limits.

## Decision

Use SQLite with migrations, foreign keys and transactions for saved data, API
usage, proposals, approvals, progress and action history. Keep credentials and
signing keys in protected storage outside the database and repository.

| Data | Retention |
| --- | --- |
| Public video/channel details | 24 hours |
| Account data and derived profile | 6 hours |
| Category names | 7 days |
| Cached API data maximum | 30 days without refresh |
| Proposals | Expiry plus seven days |
| Usage and action history | 30 days |

Logout, revoked permission and purge clear the account's saved data.

Check the whole task's allowed attempts before the first call. The project tracks
10,000 daily general units and 100 searches separately, with a 5% safety margin,
2,600-unit task cap and Pacific-midnight reset. These are configured project limits;
actual Cloud settings are outside the fixture test result. Saved-data hits cost zero.

The gateway checks the reserved allowance before each official endpoint attempt,
including nested provider calls and retries. Channel reranking is batched and
recommendation sampling respects the allowed budget. Each attempt is counted once. Creation of N videos has a
baseline `51 + 50*N` general units. Scheduled real-account checks have separate
500-unit/five-search caps. Ambiguous writes require recovery checks, not blind retries.

[Research: quota and saved data](../../brain/resources/quota-budgeting-and-caching.md) ·
[Research: protected storage](../../brain/resources/oauth-lifecycle-and-safe-storage.md) ·
[Quota tests](../../tests/unit/test_quota_and_gateway.py) ·
[Storage tests](../../tests/unit/test_storage_cache_and_state.py)
