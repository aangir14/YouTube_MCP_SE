---
title: "Keeping results and notes useful"
author: "FocusList team (Codex-assisted)"
date: 2026-12-04
type: area-note
status: active
srs_ids:
  - "TQ-5"
  - "TQ-7"
  - "TQ-8"
  - "SK-0"
  - "SB-1"
  - "SB-3"
  - "SE-5"
sources:
  - "AGENTS.md"
  - "FocusList_SRS_Condensed.docx"
  - "User submission checklist supplied 2026-12-04"
evidence:
  - "docs/testing.md"
  - "scripts/check-submission.py"
  - "tests/unit/test_skills_local_check_and_brain_refine.py"
uncertainty:
  - "Local execution cannot establish hosted CI results or human approvals"
updated: "2026-12-04"
---

# Keeping results and notes useful

Keep one copy of each skill and record its actual results. Each skill needs three
repeatable cases, including a failure. Use sample data for daily tests; a sample
test is not proof that a real account was tested.

| Information | Where to keep it |
| --- | --- |
| Test plan and results | [Testing](../../docs/testing.md) |
| Bugs and tests that prevent them returning | [Defects](../../docs/defects.md) |
| Requirements connected to tests | [Traceability](../../docs/traceability.md) |
| Exact commands and outcomes | [Test record](../../docs/testing.md#execution-results) |

Put active reviews in Projects, ongoing responsibilities in Areas, research in
Resources and replaced notes in Archive. New unreviewed notes start in Inbox.
Keep original authors and sources when combining or shortening notes.

[brain-refine](../../skills/brain/brain-refine/SKILL.md) organises notes and checks
links. [brain-query](../../skills/brain/brain-query/SKILL.md) answers with source
links. The [skill note](../resources/skill-format-and-upstream-specification.md)
and [ADR-007](../../docs/adr/ADR-007-submission-skill-layout.md) explain the folder rules.

[Offline testing note](../resources/fixture-provider-and-ci-isolation.md) ·
[delivery record](../log.md#project-delivery)
