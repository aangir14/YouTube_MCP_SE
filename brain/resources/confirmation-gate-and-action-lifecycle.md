---
title: "Approval, resume and undo"
author: "Ayush Patel"
date: 2026-11-24
type: research-note
status: active
srs_ids:
  - "FR-7.1"
  - "FR-7.2"
  - "FR-7.3"
  - "FR-7.4"
  - "FR-7.5"
  - "FR-7.7"
  - "FR-7.8"
  - "FR-7.9"
  - "FR-5.9"
  - "FR-5.10"
  - "FR-5.11"
  - "FR-5.12"
  - "DB-2"
  - "DB-3"
  - "NFR-SEC"
sources:
  - "docs/user-guide.md#create-or-recover-a-playlist"
  - "FocusList_SRS_Condensed.docx"
  - "Project_1_YouTube_MCP.pdf"
evidence:
  - "docs/testing/acceptance-cases.md#st-fr5"
  - "docs/testing/acceptance-cases.md#st-fr7"
  - "docs/testing/acceptance-cases.md#sec-approval"
  - "docs/user-guide.md#create-or-recover-a-playlist"
uncertainty:
  - "The recorded approval tests use a scripted client."
updated: "2026-12-04"
---

# Approval, resume and undo

A proposal token ties approval to an exact stored action: its videos and order,
title, privacy, action type, owner and expiry. The signature uses HMAC-SHA-256,
a keyed check that detects changes. A valid token alone is not the learner's
approval; a separate human decision is still required.

## Creation steps

1. Save and show the proposal. Its default approval window is 30 minutes.
2. After the learner approves, check the stored action, token, expiry and owner.
3. Check permission, API allowance and YouTube channel eligibility before writes.
4. Record that execution has started so simultaneous confirmations cannot run it twice.
5. Create the playlist, add approved videos in order and save progress after each
   successful step. Keep writes at most one per second.

Changed, expired or unapproved actions must not reach YouTube. Repeating a
successful confirmation returns the saved result with no additional changes.

## If something fails

Stop and report the known playlist and completed steps. If a timeout leaves an
insert or deletion uncertain, check the remote state before trying again. Do not
blindly repeat it. Resume needs a fresh proposal for the remaining videos and
fresh approval.

Undo also needs its own reviewed deletion proposal. Only playlists recorded as
created by FocusList for the same account within the retained 30-day history are
eligible. An arbitrary playlist ID must not authorise deletion.

Keep action history with IDs, time and outcomes, without tokens or personal text.
The recorded approval exchange uses a scripted MCP client; it establishes the
protocol flow rather than a specific desktop display.

[Source: SRS](../../FocusList_SRS_Condensed.docx) ·
[Detailed decision](../../docs/adr/ADR-004-playlist-action-lifecycle-and-threat-model.md) ·
[Execution tests](../../tests/unit/test_c18_playlist_execution.py) ·
[MCP approval tests](../../tests/system/test_c18_playlist_stdio.py) ·
[delivery record](../log.md#project-delivery)
