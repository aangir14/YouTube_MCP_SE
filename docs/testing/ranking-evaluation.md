# Ranking evaluation

[Ranking decision](../adr/ADR-002-discovery-analytics-and-ranking-evaluation.md) ·
[Fixed inputs](ranking-evaluation-seeds.json) ·
[Evaluation test](../../tests/unit/test_c19_ranking_evaluation.py)

## Public seed set

The v1 manifest takes lectures 1–20 from the [MIT OpenCourseWare 6.006 Spring 2020 lecture catalog](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/resources/lecture-videos/). On 2026-11-25 IST each linked MIT lecture page exposed one distinct YouTube embed ID, which was checked against the manifest. The title and short description fields are author-written labels derived from public lecture topics. They are fixture text. The `source` field links the publisher evidence for each row. The dataset uses public IDs and text only. It contains no account information, video/audio files or transcripts.

All videos double as seeds and retrieval candidates. For each seed, take the other 19 manifest video IDs, sorted ascending by ASCII codepoint. This freezes 380 directed seed–candidate pairs. Both rankers use the same 19 eligible IDs in each query. Evaluate the ranking stage at the post-eligibility seam with a frozen normalized metadata fixture. Production eligibility and provider pagination are separately tested under [ST-FR1](acceptance-cases.md#st-fr1). The source pages establish public publication by the course publisher, and current API availability and eligibility fields can change.

## Relevance judgements

Judge whether the candidate would help a learner extend the seed's central topic at the same course level. Mark `1` for a direct continuation, a specific prerequisite used by the method, a companion example, or an alternative that solves the same class of problem. Mark `0` for broad background or same-course membership alone. A course-review seed uses representative core methods as continuations of the review. Judgements are directed, so an introductory prerequisite can be relevant to an advanced seed even if the reverse order would be less useful. Assign labels from public lecture titles and topic descriptions before inspecting scores or metric results. Each seed's `judgement_basis` explains the positive set and its `relevant_candidate_ids` lists the actual positives. Every other in-pool candidate has an explicit label by complement. Popularity, uploader identity, rank position and similarity scores play no part in judging.

Treat a missing seed annotation or any out-of-pool ID as a validation error. V1 has full in-pool judgement coverage. The checked dataset has labels for all 380 pairs. The manifest and saved results identify the exact evaluated version.

## Results

Both methods ranked all 19 candidates for each of the 20 seeds. The runner fitted one corpus per seed and shared it across both methods. The 380 pairs, binary judgements, manifest version `c08-mit6006-v1` and manifest SHA-256 `24a1f4a44aa8f37c37f3213c6090334b176c3e93fbda3c2150206aa47f0770fc` match the frozen C08 input. [Full paired output](ranking-evaluation-c19-results.json)

| Method | Macro precision@5 | MRR | Adjacent score ties |
| --- | ---: | ---: | ---: |
| TF-IDF only | 0.5300 | 0.904166666667 | 281 |
| Weighted FR-1 | 0.5300 | 0.904166666667 | 281 |
| Weighted minus baseline | 0.0000 | 0.0000 | 0 |

Weighted precision@5 was **0.0700 below** the provisional 0.60 target. The ranked ID order was the same across both methods for every seed. Language and channel are constant in this fixture. Tags, category, dates and runtime are unknown, which limits what this comparison can establish about non-text weights. The existing SRS weights remain the defaults with the measured target shortfall recorded as a limitation. [Decision record](../adr/ADR-002-discovery-analytics-and-ranking-evaluation.md)

Run from the repository root. The JSON is deterministic. The benchmark timing is printed separately.

```bash
python -m focuslist.discovery.evaluate_ranking \
  --manifest docs/testing/ranking-evaluation-seeds.json \
  --output docs/testing/ranking-evaluation-c19-results.json --benchmark
```

The runner records each candidate list, both full ranked lists, labels, per-seed metrics and differences. It also reverses each candidate list to check that the result remains stable. The optional benchmark runs the weighted ranker 20 times on a separate synthetic 150-candidate corpus.
