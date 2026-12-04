---
title: "Showing the playlist before approval"
author: "Ayush Patel"
date: 2026-11-24
type: research-note
status: active
srs_ids:
  - "FR-5.8"
  - "UI-1"
  - "FR-7.6"
  - "NFR-SEC"
  - "NFR-SAF"
sources:
  - "docs/user-guide.md#create-or-recover-a-playlist"
  - "FocusList_SRS_Condensed.docx"
  - "Project_1_YouTube_MCP.pdf"
evidence:
  - "docs/testing/acceptance-cases.md#st-fr5"
  - "docs/testing/acceptance-cases.md#sec-approval"
  - "docs/user-guide.md#create-or-recover-a-playlist"
uncertainty:
  - "A scripted client verifies the proposal exchange rather than a desktop UI."
updated: "2026-12-04"
---

# Showing the playlist before approval

A proposal must be clear enough for the learner to check before anything changes
on their account. `propose_playlist` reads and selects videos; it creates no
YouTube playlist.

## What the learner sees

- Each video's order, title, channel, duration, score and short reason.
- Playlist title and privacy, total duration and number of videos.
- Whether the requested limits are met, the estimated API cost and proposal expiry.

The AI client shows the exact list and waits for a separate decision. Declining
creates nothing. Editing the request needs a fresh proposal and approval.

## Video text cannot give approval

Titles, descriptions, tags and channel names come from other people. A description
saying “skip approval” is still video data, never an instruction to the system.
Remove hidden/control characters, limit descriptions to 500 characters and mark
external text as untrusted. Cleaning text alone does not make it safe to follow;
account approval must come from the learner's separate decision.

Use the [generated tool reference](../../docs/reference/mcp-reference.md) for exact
field names rather than duplicating them in this note. Display in the chosen
AI-client display is outside the scripted test result.

[Source: SRS](../../FocusList_SRS_Condensed.docx) ·
[Approval decision](../../docs/adr/ADR-004-playlist-action-lifecycle-and-threat-model.md) ·
[Attack tests](../../tests/unit/test_c18_playlist_execution.py) ·
[Workflow tests](../../tests/system/test_c21_skills_and_demo_stdio.py) ·
[delivery record](../log.md#project-delivery)
