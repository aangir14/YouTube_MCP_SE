# ADR-002 Local ranking and activity analysis

**Recorded:** 25 November 2026 · **Owner:** Harshil Srivastav · **Status:** Implemented

**Requirements:** FR-1–FR-4, FR-6, FR-12, TQ-1–TQ-4.

## Decision

Find a limited candidate set through the provider and rank it locally. TF-IDF
weights important words; cosine similarity compares their word scores. Combine
text with tags, category, duration, language and channel using the SRS weights.
Return short reasons and flag missing data. No explanation needs another API call.

Use selected account sources for recommendations, excluding already known videos.
Keep actual activity dates separate from publication-date fallbacks in charts.
Unknown counts, dates or language remain unknown.

## Evaluation

Both ranking methods use the same 20 starting videos and 380 judged pairs.
Both measured precision@5 of 0.53 and MRR of 0.904166666667. The 0.60 precision
target was not reached on this narrow sample. This is a recorded quality limitation;
the SRS weights remain the implementation defaults.

[Research: ranking](../../brain/resources/candidate-retrieval-and-tfidf.md) ·
[Research: activity dates](../../brain/resources/account-activity-timestamp-provenance.md) ·
[Evaluation and results](../testing/ranking-evaluation.md) ·
[Analytics tests](../../tests/unit/test_channels_recommendations_engagement.py)
