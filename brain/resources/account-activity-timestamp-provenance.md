---
title: "Choosing dates for activity charts"
author: "Harshil Srivastav"
date: 2026-11-22
type: research-note
status: active
srs_ids:
  - "FR-3"
  - "FR-4"
  - "TQ-3"
sources:
  - "https://developers.google.com/youtube/data/reference/rest/v3/videos/list"
  - "https://developers.google.com/youtube/data/reference/rest/v3/videos"
  - "https://developers.google.com/youtube/data/reference/rest/v3/videos/getRating"
  - "https://developers.google.com/youtube/data/reference/rest/v3/channels"
  - "https://developers.google.com/youtube/data/reference/rest/v3/playlistItems"
  - "https://developers.google.com/youtube/data/reference/rest/v3/subscriptions/list"
  - "https://developers.google.com/youtube/data/reference/rest/v3/subscriptions"
evidence:
  - "docs/testing/acceptance-cases.md#st-fr4"
  - "docs/testing/acceptance-cases.md#st-fr3"
  - "docs/testing/acceptance-cases.md#neg-profile"
uncertainty:
  - "Like-event timing is unknown; publication fallback is labelled."
updated: "2026-12-04"
---

# Choosing dates for activity charts

We must say what a date actually means. A video's publication date is not the
date the learner liked it, and neither is watch history.

| Record | Date to use |
| --- | --- |
| Selected playlist item | Date the video was added to that playlist, when available |
| Subscription | Date the subscription was created, when available |
| Liked video | A verified like-event date if one is available; otherwise treat it as unknown |
| Video without a usable activity date | Its publication date, clearly labelled as a fallback |

If neither usable date exists, exclude the item from time-based charts and report
how many items were left out. Do not use download time, list position or the
channel's creation date as a replacement.

Example: a video published in September but added to a playlist in October
belongs in October's playlist-add chart. A liked video with only a September
publication date can appear in September only with the fallback warning.

No approved account observation in this record establishes that the
Liked Videos playlist's add date reliably equals the date of the like action.
The fallback is implemented, but this real-data question is not closed.

Tests check mixed date sources, undated items, weekly/monthly groups and period
comparisons. Percentage change is unknown when the earlier count is zero.

[Sources: playlist-item dates](https://developers.google.com/youtube/data/reference/rest/v3/playlistItems),
[subscription dates](https://developers.google.com/youtube/data/reference/rest/v3/subscriptions) ·
[SRS](../../FocusList_SRS_Condensed.docx) ·
[Analytics decision](../../docs/adr/ADR-002-discovery-analytics-and-ranking-evaluation.md) ·
[Tests](../../tests/unit/test_channels_recommendations_engagement.py) ·
[delivery record](../log.md#project-delivery)
