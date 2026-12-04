---
title: "Handling missing video details"
author: "Harshil Srivastav"
date: 2026-11-22
type: research-note
status: active
srs_ids:
  - "FR-1"
  - "FR-2"
  - "FR-3"
  - "FR-4"
  - "FR-6"
  - "TQ-4"
sources:
  - "Project_1_YouTube_MCP.pdf"
  - "https://developers.google.com/youtube/data/reference/rest/v3/videos"
  - "https://developers.google.com/youtube/data/reference/rest/v3/channels"
  - "https://developers.google.com/youtube/data/reference/rest/v3/search/list"
  - "https://developers.google.com/youtube/data/reference/rest/v3/videoCategories/list"
evidence:
  - "docs/testing/acceptance-cases.md#neg-metadata"
  - "docs/testing/acceptance-cases.md#neg-profile"
  - "docs/testing/acceptance-cases.md#neg-unavailable"
  - "docs/testing/acceptance-cases.md#st-fr4"
  - "docs/testing/acceptance-cases.md#st-fr6"
uncertainty:
  - "Missing language is not a verified language match."
updated: "2026-12-04"
---

# Handling missing video details

Missing does not mean zero. A hidden subscriber count is unknown; a reported
count of zero is a real value. The same distinction applies to tags, language,
duration and statistics.

| Situation | Expected behaviour |
| --- | --- |
| Tags, description or language are missing | Name the missing fields and show lower confidence where appropriate |
| A video is private or deleted | Exclude it from suggestions; report an unavailable starting video clearly |
| Channel count is hidden | Keep it unknown and flag it |
| Account sources are empty | Return `NO_PROFILE_DATA` rather than inventing interests |
| Account permission is missing | Return `AUTH_REQUIRED` before reading account data |
| Duration or category name is missing | Calculate only from known values and explain omissions |

Search language is only a hint. An explicit language requirement needs supporting
video details or the documented policy for unknown language. Do not label an
unknown language as a verified match.

For example, durations of 5, 10 and 20 minutes have a mean of 700 seconds and a
median of 600 seconds. A fourth item with no duration does not count as zero.
Periods with fewer than ten observations carry a small-sample warning.

[Sources: video fields](https://developers.google.com/youtube/data/reference/rest/v3/videos),
[channel fields](https://developers.google.com/youtube/data/reference/rest/v3/channels) ·
[SRS](../../FocusList_SRS_Condensed.docx) ·
[Mock API tests](../../tests/integration/test_live_provider_mock.py) ·
[Analytics tests](../../tests/unit/test_channels_recommendations_engagement.py) ·
[delivery record](../log.md#project-delivery)
