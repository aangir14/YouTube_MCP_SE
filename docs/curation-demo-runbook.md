# FocusList Team Curation & Safety Demonstration Runbook

**Owner:** Ayush Patel (C21) · **SRS:** FR-5, FR-7, FR-8, SK-2, SK-5, SE, SB, TBD-1, TBD-9  
**Reference Walkthrough:** [Curation Walkthrough](curation-walkthrough.md) · [C21 Evidence](testing/c21-skills-and-curation-demo-evidence.md) · [Stage 4 Review](stage-4-review.md)

---

## 1. Role-Specific Demonstration Responsibilities

| Teammate | Role & Demo Segment | Key Tools / Skills |
| :--- | :--- | :--- |
| **Aangir Doshi** | Platform, quota/auth readiness, MCP client setup, and read-side intelligence | `auth_status`, `get_quota_status`, `estimate_quota`, `brain-ingest`, `local-check` |
| **Harshil Srivastav** | Discovery, ranking explanations, engagement analytics, and playlist audit | `get_video_details`, `similar_videos`, `similar_channels`, `recommend_videos`, `analyse_engagement`, `audit_playlist`, `playlist-audit` |
| **Ayush Patel** | End-to-end 5-step curation workflow (`SK-2`), explicit approval gate, partial/undo recovery, and `brain-query` | `propose_playlist`, `confirm_playlist`, `undo_playlist`, `analyse_playlist`, `video-to-playlist`, `brain-query` |

## 2. Five-Step Course Workflow Script (Fixture Mode Default)

From the checkout run `python -m scripts.demo_focuslist` to rehearse over MCP stdio. It creates a temporary synthetic fixture library containing the recursion seed, 12 eligible 10-minute videos and activity from all three account sources. The script exercises every tool and deletes its temporary state on exit. Its approval callback represents a synthetic learner decision. For an interactive rehearsal, call `write_demo_fixtures` from that module with a new temporary directory and configure the AI client with `focuslist serve --provider fixture --fixture-dir <directory>`.

1. **Natural-Language Request & Seed Inspection (`get_video_details`)**:
   - Learner prompt: *"Build a two-hour English study playlist on recursion with every video at most 20 minutes, starting from seed `rec_0000000`."*
   - Server returns seed metadata with `untrusted_metadata: true`.
2. **Similar Candidate Discovery (`similar_videos`)**:
   - Retrieve related candidates and confirm constraints (`topic="recursion"`, `target_duration="PT2H"`, `max_item_duration="PT20M"`, `language="en"`).
3. **Read-Only Proposal & Pause (`propose_playlist`)**:
   - Display ordered `items`, `total_duration`, `item_count` (12 items / `PT2H` in Appendix B baseline; 3 items / `PT30M` in fast fixture rehearsal), `constraint_status`, `estimated_write_cost`, `proposal_id`, and expiry.
   - **Stop** and wait for an explicit human decision in a separate turn (`0` provider writes).
4. **Separate Explicit Confirmation (`confirm_playlist`)**:
   - Pass unchanged `proposal_id` and `token` to `confirm_playlist` after explicit approval (via MCP elicitation or client confirmation).
   - Server executes 1 `create_playlist` + N ordered `insert_playlist_item` calls at ≤ 1 write/sec.
5. **Post-Create Summary (`analyse_playlist`)**:
   - Call `analyse_playlist` with the created `playlist_id` to display `total_items`, `total_duration`, and `top_channels`.

## 3. Safety, Negative, and Recovery Paths

- **Decline**: Rejecting at Step 3 ends cleanly with `writes=0`.
- **Constraint Edit**: Changing `target_duration` (e.g. `PT30M` → `PT40M`) issues a fresh `proposal_id` and `confirmation_token`; the superseded proposal is never confirmed.
- **Quota Rejection**: When remaining units are below `estimated_write_cost` (or preflight read budget), `propose_playlist` / `confirm_playlist` fails closed with `0` outbound writes.
- **Partial Creation & Resume**: On mid-run failure (`PARTIALLY_CREATED`), reconcile recorded progress and issue a fresh proposal covering only remaining items (`tests/system/test_c18_playlist_stdio.py`).
- **Controlled Undo (`undo_playlist`)**: Proposes deletion only for an eligible FocusList-created playlist in retained action history; requires its own separate confirmation token.

## 4. Live Test-Account Operator Consent Prerequisites

When moving from `FOCUSLIST_PROVIDER=fixture` to an authorised live test account (`TBD-7`, `C22`):
1. Operator must explicitly authorise OAuth login (`focuslist auth login`) and confirm the single write scope (`FR-9.3`, `TBD-6`) for playlist creation/deletion.
2. Verify `focuslist auth status` shows the expected read scope and Testing-mode token age under seven days. Use an account with an active YouTube channel. The confirmation preflight checks channel eligibility and blocks writes with `NO_YOUTUBE_CHANNEL` when required.
3. Verify `focuslist quota` fits the scheduled/demo budget before dispatching `confirm_playlist` or `undo_playlist`.
