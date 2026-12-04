---
title: "Finding and ranking related videos"
author: "Harshil Srivastav"
date: 2026-11-22
type: research-note
status: active
srs_ids:
  - "FR-1"
  - "FR-2"
  - "FR-3"
  - "FR-6"
  - "TQ-1"
  - "TQ-3"
  - "TQ-4"
sources:
  - "Project_1_YouTube_MCP.pdf"
  - "https://developers.google.com/youtube/data/reference/rest/v3/search/list"
  - "https://developers.google.com/youtube/data/reference/rest/v3/channels"
  - "https://developers.google.com/youtube/data/reference/rest/v3/playlistItems/list"
  - "https://developers.google.com/youtube/data/reference/rest/v3/videos/list"
  - "https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting"
  - "https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html"
evidence:
  - "docs/testing/acceptance-cases.md#st-fr1"
  - "docs/testing/acceptance-cases.md#st-fr2"
  - "docs/testing/acceptance-cases.md#st-fr3"
  - "docs/testing/acceptance-cases.md#neg-input"
  - "docs/testing/acceptance-cases.md#neg-unavailable"
  - "docs/testing/acceptance-cases.md#ut-score"
uncertainty:
  - "The measured ranking result is below the original 0.60 target."
updated: "2026-12-04"
---

# Finding and ranking related videos

The official API does not give us a related-videos ranking or watch history.
We collect a limited set of candidates, then compare their video and channel
information locally.

TF-IDF gives more importance to useful words and less to words common across the
candidate set. Cosine similarity compares the resulting word scores. We then
combine that text score with other relevant details. Results include a short
reason; missing information is flagged rather than guessed.

## Retrieval limits from the SRS

| Feature | Main limits |
| --- | --- |
| Similar videos | Two searches and one seed-channel uploads page; at most 150 candidates; exclude the starting video and duplicates |
| Similar channels | Three searches, at most 100 candidates; use up to 20 recent uploads for the seed and rerank the strongest ten |
| Recommendations | Selected likes, subscriptions and playlists; at most three searches; exclude videos already liked or in the loaded playlists |

Similar-video scoring uses text, tags, category, duration, language and channel.
Recommendations use interests, freshness, duration fit and channel affinity.
Current [weights](../../src/focuslist/ranking_weights.py) follow the SRS. An older
recommendation-weight mismatch was corrected in C17; keep 0.60/0.15/0.15/0.10.
Similar-video ties use newest publication date, then video ID.

Checks cover equivalent URL forms, invalid IDs, repeated candidates, unavailable
videos and consistent scores. Ranking quality remains below its provisional
target; see the [evaluation note](ranking-evaluation-metrics.md).

[Sources: TF-IDF](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting),
[cosine similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html) ·
[SRS](../../FocusList_SRS_Condensed.docx) ·
[Ranking decision](../../docs/adr/ADR-002-discovery-analytics-and-ranking-evaluation.md) ·
[Video tests](../../tests/unit/test_video_ranking.py) ·
[delivery record](../log.md#project-delivery)
