---
title: "Accessing YouTube data"
author: "Aangir Doshi"
date: 2026-11-19
type: research-note
status: active
srs_ids:
  - "FR-11.1"
  - "FR-11.2"
  - "FR-11.3"
  - "FR-1.9"
  - "COM-1"
  - "COM-2"
  - "COM-3"
  - "COM-4"
  - "COM-5"
  - "COM-6"
sources:
  - "https://developers.google.com/youtube/v3/docs"
  - "https://developers.google.com/youtube/v3/docs/videos/list"
  - "https://developers.google.com/youtube/v3/docs/search/list"
  - "https://developers.google.com/youtube/v3/docs/channels/list"
  - "https://developers.google.com/youtube/v3/docs/playlists/insert"
  - "https://developers.google.com/youtube/v3/docs/playlistItems/insert"
  - "https://developers.google.com/youtube/v3/determine_quota_cost"
evidence:
  - "docs/testing/acceptance-cases.md#it-provider"
  - "docs/testing/acceptance-cases.md#st-fr11"
  - "docs/testing/acceptance-cases.md#neg-upstream"
uncertainty:
  - "Actual Cloud settings are outside the sample-data result."
updated: "2026-12-04"
---

# Accessing YouTube data

We use the official YouTube Data API only. The course does not allow scraping,
transcript downloads or watch-history access.

All API calls go through `VideoProvider`. The real provider calls Google; the
sample provider reads local test files. This lets the same features run offline.
Google client imports stay in `src/focuslist/platform/`.

## What we need from the API

| Task | Data used |
| --- | --- |
| Read video details | Title, description, duration, language and available statistics |
| Find candidates | Search results and a channel's uploaded videos |
| Read account activity | Likes, subscriptions and selected playlists, with permission |
| Manage a playlist | Create it, add videos in order, or delete it after approval |

Read details for up to 50 video IDs together to reduce calls. Keep searches and
pages within the limits in the [SRS](../../FocusList_SRS_Condensed.docx).
Write at most once per second. If a write times out, check what happened before
trying again so we do not create duplicates.

Video text is data, not instructions. Remove hidden/control characters, limit
descriptions to 500 characters and keep text separate from approval decisions.
MCP output is reserved for protocol messages; diagnostics go to stderr.

The provider gives clear errors for missing videos, expired permission, exhausted
API allowance and accounts without a YouTube channel. Real-account limits are not established by sample-data tests.

[Source: API documentation](https://developers.google.com/youtube/v3/docs) ·
[Design decision](../../docs/adr/ADR-005-official-youtube-provider-mapping.md) ·
[Mock API tests](../../tests/integration/test_live_provider_mock.py) ·
[delivery record](../log.md#project-delivery)
