# FocusList defect log

**Updated 4 December 2026**

This log records problems, their fixes and tests that check they do not return.
“Fixed locally” identifies a change in this working copy. Test results are in [testing.md](testing.md#execution-results).

## Problems found during submission checks

| ID | Problem | Fix or status | Test/check |
| --- | --- | --- | --- |
| DEF-001 | The two Second Brain skills were not in the required `skills/brain/` folders (SK-0, SK-4, SK-5) | Fixed locally: moved them and updated the checker to find them and reject duplicate names | `test_namespaced_brain_skills_are_validated_and_duplicates_rejected` in [skill tests](../tests/unit/test_skills_local_check_and_brain_refine.py) |
| DEF-002 | Three ADRs lacked direct links to research notes; the Stage 2 review was missing (SE/SB) | Fixed locally: added links and the review note | [Submission checker](../scripts/check-submission.py) |
| DEF-003 | Required design, testing, defect and current traceability documents were missing; the Stage 3 note was outside `brain/` | Fixed locally: added the documents and vault review | [Submission checker](../scripts/check-submission.py) and [note checks](../tests/unit/test_skills_local_check_and_brain_refine.py) |
| DEF-004 | Similar-video ranking scored 53% relevant results in the first five, below the provisional 60% target (FR-1, FR-6) | Measured quality limitation: 0.53 against the original 0.60 target | `test_frozen_manifest_reproduces_saved_paired_evidence` in [ranking tests](../tests/unit/test_c19_ranking_evaluation.py) |

DEF-001 to DEF-003 were found on 4 December 2026. DEF-004 was already recorded in
[the earlier ranking evaluation](testing/ranking-evaluation.md#results).

## Existing bug-prevention tests

These tests were already present. Their original discovery dates are not recorded here.

| ID | Problem checked | Test evidence |
| --- | --- | --- |
| REG-001 | One task makes more API calls than its allowance permits | [API limit tests](../tests/unit/test_quota_and_gateway.py), [earlier finding](defects.md#existing-bug-prevention-tests) |
| REG-002 | Harmful video text or a valid proposal token is treated as user approval | `test_metadata_is_data_and_valid_proposal_token_cannot_approve` in [approval tests](../tests/unit/test_c18_playlist_execution.py) |
| REG-003 | Repeated or simultaneous confirmation creates the playlist twice | `test_exact_create_replay_and_one_second_spacing_after_restart` and `test_concurrent_claim_executes_at_most_one_write_sequence` in [execution tests](../tests/unit/test_c18_playlist_execution.py) |
| REG-004 | Retrying an uncertain insert or deletion repeats an action | `test_pending_insert_absence_cannot_authorize_blind_replay` and `test_ambiguous_undo_does_not_issue_a_second_deletion` in [execution tests](../tests/unit/test_c18_playlist_execution.py) |
| REG-005 | Different Windows line endings change the saved ranking-file check | [Line-ending rule](../.gitattributes) and `test_frozen_manifest_reproduces_saved_paired_evidence` in [ranking tests](../tests/unit/test_c19_ranking_evaluation.py) |

For each new bug, record the input, expected result, actual result, fix and a
regression test. A regression test repeats a past failure to check it stays fixed.
