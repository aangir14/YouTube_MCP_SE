# C21 Product Skills (`SK-2`, `SK-5`) and Curation Demo Evidence

Verified 30 November 2026 (IST) by Ayush Patel on `c21/skills-and-curation-demo` (`FOCUSLIST_PROVIDER=fixture`). [C21 plan](../../FocusList_Commit_Plan.md#c21-finish-product-skills-and-the-curation-demo) · [Runbook](../curation-demo-runbook.md) · [Stage 4 Review](../stage-4-review.md)

## 1. `video-to-playlist` (`SK-2`) Five-Step Fixture Trace & `SKE-SK2`

- **Skill package:** [`skills/video-to-playlist/SKILL.md`](../../skills/video-to-playlist/SKILL.md)
- **MCP exposure:** Registered resource `focuslist://skills/video-to-playlist` and prompt `video-to-playlist` in [`src/focuslist/server.py`](../../src/focuslist/server.py), with [`docs/reference/mcp-reference.md`](../reference/mcp-reference.md) regenerated to stay in sync.
- **Runner:** [`src/focuslist/skills/video_to_playlist.py`](../../src/focuslist/skills/video_to_playlist.py) (`run_video_to_playlist_workflow`).

| Case | Test ID | Observed Behaviour |
| :--- | :--- | :--- |
| **Positive (5-Step Trace)** | [`test_ske_sk2_five_step_happy_path_and_resource_registration`](../../tests/system/test_c21_skills_and_demo_stdio.py#L61-L108) | Verified `focuslist://skills/video-to-playlist` and prompt `video-to-playlist`, ran `get_video_details` -> `similar_videos` -> `propose_playlist`, paused with `0` writes, confirmed via MCP elicitation with unchanged `proposal_id` & `token`, wrote 1 `create_playlist` + ordered `insert_playlist_item`s, and verified `analyse_playlist` summary. |
| **Boundary (Decline & Edit)** | [`test_ske_sk2_decline_and_edit_reproposal_zero_unapproved_writes`](../../tests/system/test_c21_skills_and_demo_stdio.py#L111-L154) | Decline produced `0` writes; editing `target_duration` (`PT30M` → `PT40M`) generated a distinct second `confirmation_token`, and only the revised proposal was confirmed (`4` items). |
| **Negative (Budget & Missing Seed)** | [`test_ske_sk2_budget_denial_and_unavailable_seed_halt_with_zero_writes`](../../tests/system/test_c21_skills_and_demo_stdio.py#L157-L185) | `units=2` over-budget and `missing1234` unavailable seed both halted cleanly with `writes=0`. |

## 2. `brain-query` (`SK-5`) & `SKE-SK5`

- **Skill package:** [`skills/brain-query/SKILL.md`](../../skills/brain-query/SKILL.md)
- **Implementation:** [`src/focuslist/skills/brain_query.py`](../../src/focuslist/skills/brain_query.py) (`query_vault`, `draft_spec_update`).

| Case | Test ID | Observed Behaviour |
| :--- | :--- | :--- |
| **Positive (Cited Answer)** | [`test_ske_sk5_cited_vault_answer_and_zero_calls`](../../tests/unit/test_skills_local_check_and_brain_refine.py#L406-L433) | Answered from synthetic vault note with exact path (`resources/confirmation-gate.md`), SRS IDs (`FR-7.1`), `0` evidence gaps, and `0` YouTube calls/writes. |
| **Boundary (Reviewable Draft)** | [`test_ske_sk5_reviewable_adr_srs_draft_without_mutation`](../../tests/unit/test_skills_local_check_and_brain_refine.py#L436-L468) | Generated `DRAFT_READY` ADR update with `review_required=True`, PR checklist, cited note, and `written_files=[]` (zero canonical mutations). |
| **Negative (Evidence Gaps)** | [`test_ske_sk5_missing_evidence_and_unsupported_gap_flagged`](../../tests/unit/test_skills_local_check_and_brain_refine.py#L471-L499) | Flagged missing evidence links, `MISSING_*` uncertainty markers, and `draft` status; unsupported query returned `supported=False` with explicit gap notice. |

## 3. Complete `SK-1`–`SK-6` Inventory & Offline CI Gate

- `validate_all_skills(REPO_ROOT / "skills", repo_root=REPO_ROOT, require_all_six=True)` passed with all 6 skills present and `pending_skills == []`.
- `python -m focuslist.platform.compliance` passed (`Skills present: ['brain-ingest', 'brain-query', 'brain-refine', 'local-check', 'playlist-audit', 'video-to-playlist']`, zero import violations, zero secret findings, `mcp-reference.md` in sync, `local-check: PASS`).
