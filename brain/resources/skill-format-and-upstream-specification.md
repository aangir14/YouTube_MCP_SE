---
title: "Skill files and checks"
author: "Ayush Patel"
date: 2026-11-24
type: research-note
status: active
srs_ids:
  - "SK-0"
  - "SK-2"
  - "SE-6"
sources:
  - "builtin/skills/agy-customizations/SKILL.md"
  - "FocusList_SRS_Condensed.docx"
  - "Project_1_YouTube_MCP.pdf"
evidence:
  - "docs/testing/acceptance-cases.md#sk-metadata"
  - "docs/testing/acceptance-cases.md#ske-sk2"
uncertainty:
  - "The stated format limits are repository rules rather than universal client rules."
updated: "2026-12-04"
---

# Skill files and checks

A skill is a short set of instructions for a repeatable task. Each FocusList
skill has its own folder and an uppercase `SKILL.md` file. It links to a
supporting research note and explains the steps, errors and approval points.

## Format used by this repository

The file starts with YAML fields `name` and `description`. The checker requires
a lowercase name matching the folder, at most 64 characters, and a description
of at most 1,024 characters. These are FocusList's checked format rules. The older
research cited a built-in Antigravity guide that is not included in this checkout;
this note does not establish universal rules for every AI client.

Each skill has at least three repeatable evaluations, including a failure or
harmful-input case. Product skills are also available through MCP prompts/resources.
The recorded client verification uses the scripted MCP interface.

| Skill | Purpose |
| --- | --- |
| local-check | Check dependencies, test the server, fetch sample details and stop it |
| video-to-playlist | Read a starting video, find related videos, propose, wait for approval, create and analyse |
| brain-ingest | Add a source note with its author, evidence and open questions |
| brain-refine | Organise notes, combine duplicates and check links |
| brain-query | Answer with note sources and prepare reviewable drafts |
| playlist-audit | Read a playlist and report problems without changing it |

Submission 2 requires brain-refine and brain-query under `skills/brain/`.
One copy of each skill and duplicate-name checks keep the instructions consistent.
The repository format rules are implemented and tested.

[Source: SRS](../../FocusList_SRS_Condensed.docx) ·
[Folder decision](../../docs/adr/ADR-007-submission-skill-layout.md) ·
[brain-refine](../../skills/brain/brain-refine/SKILL.md) ·
[brain-query](../../skills/brain/brain-query/SKILL.md) ·
[Checker](../../src/focuslist/skills/validator.py) ·
[Evaluation results](../../docs/testing.md#skill-evaluation-results) ·
[delivery record](../log.md#project-delivery)
