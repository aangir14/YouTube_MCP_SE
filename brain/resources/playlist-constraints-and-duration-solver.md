---
title: "Selecting videos for a time limit"
author: "Ayush Patel"
date: 2026-11-24
type: research-note
status: active
srs_ids:
  - "FR-5.1"
  - "FR-5.2"
  - "FR-5.3"
  - "FR-5.4"
  - "FR-5.5"
  - "FR-5.6"
  - "FR-5.7"
  - "FR-5.15"
  - "NFR-PERF"
  - "TQ-1"
sources:
  - "docs/user-guide.md#create-or-recover-a-playlist"
  - "FocusList_SRS_Condensed.docx"
  - "Project_1_YouTube_MCP.pdf"
evidence:
  - "docs/testing/acceptance-cases.md#ut-solver"
  - "docs/testing/acceptance-cases.md#neg-constraint"
  - "docs/user-guide.md#create-or-recover-a-playlist"
uncertainty:
  - "The 30-item default is a configured choice, not a measured learner preference."
updated: "2026-12-04"
---

# Selecting videos for a time limit

The learner supplies a topic, target playlist duration and maximum video length.
We check the inputs first, remove unsuitable videos, then choose a useful set
whose total duration fits the target.

## Important rules

- Topic must contain 1–200 characters. Durations must be valid and consistent.
- Default language is English, minimum duration is two minutes and privacy is private.
- Default total-duration tolerance is 5%. For a two-hour target, that is 114–126 minutes.
- Default item limit is 30; the hard maximum is 50. Learner feedback on the
  default is not part of the recorded sample-data evaluation.
- Exclude duplicate, unavailable, nonpublic, live and upcoming videos; exclude
  age-restricted items by default.
- Enforce video-length and language rules before selecting the final set.

The selector tracks possible duration totals and compares suitable combinations.
This is dynamic programming: it reuses earlier partial results instead of trying
every complete playlist from scratch. Durations are stored in whole seconds, and
the same candidates and limits give the same result.

If the target cannot be met, report the nearest achievable duration and unmet
limits. Do not quietly include an overlong or wrong-language video to fill time.
A new request needs a new proposal and approval.

Ordering can follow a learning path, relevance or publication date. Study sessions
keep whole videos together. The SRS performance target is two seconds for a
120-minute selection from 200 candidates on the specified test runner.

[Source: SRS](../../FocusList_SRS_Condensed.docx) ·
[Selection decision](../../docs/adr/ADR-004-playlist-action-lifecycle-and-threat-model.md) ·
[Selection tests](../../tests/unit/test_curation_constraints_and_solver.py) ·
[Worked examples](../../docs/user-guide.md#create-or-recover-a-playlist) ·
[delivery record](../log.md#project-delivery)
