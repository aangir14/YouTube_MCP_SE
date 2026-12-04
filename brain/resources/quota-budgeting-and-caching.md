---
title: "API limits and saved data"
author: "Aangir Doshi"
date: 2026-11-19
type: research-note
status: active
srs_ids:
  - "FR-10.1"
  - "FR-10.2"
  - "FR-10.3"
  - "FR-10.4"
  - "FR-10.5"
  - "FR-10.6"
  - "FR-10.7"
  - "FR-10.8"
  - "FR-10.9"
  - "FR-11.4"
  - "FR-11.5"
  - "FR-11.6"
  - "FR-11.7"
  - "FR-11.8"
  - "FR-11.9"
  - "NFR-QUOTA-01"
  - "DB-1"
  - "DB-2"
  - "DB-3"
sources:
  - "https://developers.google.com/youtube/v3/determine_quota_cost"
  - "https://cloud.google.com/docs/quota"
  - "FocusList_SRS_Condensed.docx Section 4.10, 5.1, Appendix B"
  - "brain/log.md#project-delivery"
evidence:
  - "docs/testing/acceptance-cases.md#it-quota"
  - "docs/testing/acceptance-cases.md#it-cache"
  - "docs/testing/acceptance-cases.md#st-fr10"
uncertainty:
  - "Configured limits describe the project baseline, not an observed Cloud allocation."
updated: "2026-12-04"
---

# API limits and saved data

Quota means the API usage allowance. We estimate the whole task before calling
YouTube. If it cannot fit, reject it before the first call. The estimate includes
possible retries, and actual attempts are counted.

## Project defaults

| Limit | SRS value |
| --- | --- |
| Daily general allowance | 10,000 units, with 5% kept as a safety margin |
| Daily search allowance | 100 searches, counted separately |
| One task | At most 2,600 general units |
| Scheduled real-account check | At most 500 general units and five searches |
| Daily reset | Midnight Pacific Time, including daylight-saving changes |

These are the project baseline, not proof of the approved Cloud account's current
allocation. Earlier notes counted each search as 100 general
units; the current SRS and code track searches in their own allowance. Use the
shared [cost table](../../src/focuslist/platform/quota.py) for implementation.

Creating a playlist with N videos costs `51 + 50*N` general units before retries:
one channel check, playlist creation and one insertion per video. Twelve videos
cost 651 units for confirmation. The full SRS example, including discovery,
costs 654 general units and three searches.

## Reusing and removing saved data

| Data | Normal lifetime |
| --- | --- |
| Public video/channel details | 24 hours |
| Account data and recommendation profile | 6 hours |
| Category names | 7 days |

No cached API data is kept beyond 30 days without refresh. A saved-data hit uses
no API allowance. Remove expired entries at startup and during daily local
cleanup. Logout or purge removes the account's saved data. Proposals remain until
expiry plus seven days; action history and usage records remain for 30 days.

[Source: SRS](../../FocusList_SRS_Condensed.docx) ·
[Storage decision](../../docs/adr/ADR-006-platform-storage-quota-and-write-contracts.md) ·
[API-limit tests](../../tests/unit/test_quota_and_gateway.py) ·
[Storage tests](../../tests/unit/test_storage_cache_and_state.py) ·
[delivery record](../log.md#project-delivery)
