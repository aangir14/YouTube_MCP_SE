---
title: "Checking ranking quality"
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
sources:
  - "FocusList_SRS_Condensed.docx"
  - "https://ir-measur.es/en/latest/measures.html#p"
  - "https://ir-measur.es/en/latest/measures.html#rr"
evidence:
  - "docs/testing/acceptance-cases.md#qa-relevance"
  - "docs/testing/acceptance-cases.md#ut-score"
  - "docs/testing/acceptance-cases.md#st-fr6"
uncertainty:
  - "Precision at 5 is 0.53 against the original 0.60 target on one course."
updated: "2026-12-04"
---

# Checking ranking quality

We compare text-only scoring with the full weighted scoring using the same
candidates and relevance labels. A label says whether a candidate is useful for
the starting video's topic. Labels are fixed before comparing the methods.

## Measures

- **Precision@5:** relevant results in the first five, divided by five. Three
  useful results out of five give 0.60. Missing positions earn no credit.
- **MRR:** how early the first relevant result appears, averaged across starting
  videos. A first useful result at position two gives 1/2 for that video.

Example: labels `0, 1, 0, 1, 0` give precision@5 of 0.40 and reciprocal rank of
0.50. Moving a useful result to first place raises reciprocal rank to 1.00;
precision@5 stays 0.40 if two useful results remain in the first five.

## Recorded result

C08 fixed 20 public starting videos and 380 judged candidate pairs for the
comparison. C19 measured both methods at **0.53 precision@5**
and **0.904166666667 MRR**. Their ranking orders were identical on this set.
The weighted method is 0.07 below the provisional 0.60 precision target, so
**the target shortfall is a recorded limitation**.

The sample has limited extra video details and comes from one course. It cannot
show that the chosen weights are best for all topics. Keep the SRS weights until
a reviewed change has better evidence.

[Source definitions](https://ir-measur.es/en/latest/measures.html) ·
[SRS](../../FocusList_SRS_Condensed.docx) ·
[Dataset and method](../../docs/testing/ranking-evaluation.md) ·
[Measured comparison](../../docs/testing/ranking-evaluation.md#results) ·
[Regression test](../../tests/unit/test_c19_ranking_evaluation.py) ·
[delivery record](../log.md#project-delivery)
