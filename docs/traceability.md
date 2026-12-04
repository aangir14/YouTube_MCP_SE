# FocusList traceability table

**Updated 4 December 2026**

This table connects each requirement to its tests, skills and supporting notes.
The [SRS](../FocusList_SRS_Condensed.docx) defines the requirements. Results are in
[testing.md](testing.md). The implementation and its test files are recorded below.

## Feature requirements

| Requirement | Tests | Related skill | Supporting note | Implementation PR |
| --- | --- | --- | --- | --- |
| FR-1 Similar videos | [Video ranking](../tests/unit/test_video_ranking.py), [MCP system test](../tests/system/test_video_discovery_stdio.py) | video-to-playlist | [Finding similar videos](../brain/resources/candidate-retrieval-and-tfidf.md) | [#13](https://github.com/aangir14/YouTube_MCP_SE/pull/13) |
| FR-2 Similar channels | [Function tests](../tests/unit/test_channels_recommendations_engagement.py), [MCP test](../tests/system/test_c17_mcp_stdio.py) | No separate skill | [Missing video details](../brain/resources/missing-metadata-and-sparse-fixtures.md) | [#16](https://github.com/aangir14/YouTube_MCP_SE/pull/16) |
| FR-3 Recommendations | [Function tests](../tests/unit/test_channels_recommendations_engagement.py), [MCP test](../tests/system/test_c17_mcp_stdio.py) | No separate skill | [Finding related content](../brain/resources/candidate-retrieval-and-tfidf.md) | [#16](https://github.com/aangir14/YouTube_MCP_SE/pull/16) |
| FR-4 Engagement analysis | [Calculations](../tests/unit/test_channels_recommendations_engagement.py), [MCP test](../tests/system/test_c17_mcp_stdio.py) | No separate skill | [Activity dates](../brain/resources/account-activity-timestamp-provenance.md) | [#16](https://github.com/aangir14/YouTube_MCP_SE/pull/16) |
| FR-5 Playlist creation | [Selection tests](../tests/unit/test_curation_constraints_and_solver.py), [full workflow](../tests/system/test_c21_skills_and_demo_stdio.py) | video-to-playlist | [Playlist limits](../brain/resources/playlist-constraints-and-duration-solver.md) | [#11](https://github.com/aangir14/YouTube_MCP_SE/pull/11), [#14](https://github.com/aangir14/YouTube_MCP_SE/pull/14), [#18](https://github.com/aangir14/YouTube_MCP_SE/pull/18), [#21](https://github.com/aangir14/YouTube_MCP_SE/pull/21) |
| FR-6 Ranking explanations | [Score tests](../tests/unit/test_c19_ranking_evaluation.py), [MCP test](../tests/system/test_c19_playlist_stdio.py) | video-to-playlist, playlist-audit | [Ranking evaluation](../brain/resources/ranking-evaluation-metrics.md) | [#19](https://github.com/aangir14/YouTube_MCP_SE/pull/19) |
| FR-7 Approval and undo | [Approval tests](../tests/unit/test_c18_playlist_execution.py), [MCP test](../tests/system/test_c18_playlist_stdio.py) | video-to-playlist | [Approval workflow](../brain/resources/confirmation-gate-and-action-lifecycle.md) | [#18](https://github.com/aangir14/YouTube_MCP_SE/pull/18) |
| FR-8 Video order and study sessions | [Ordering tests](../tests/unit/test_c18_playlist_execution.py), [MCP test](../tests/system/test_c18_playlist_stdio.py) | video-to-playlist | [Playlist selection](../brain/resources/playlist-constraints-and-duration-solver.md) | [#18](https://github.com/aangir14/YouTube_MCP_SE/pull/18) |
| FR-9 Google permission and account storage | [Account tests](../tests/unit/test_oauth_and_storage.py), [CLI/MCP tests](../tests/system/test_platform_mcp_and_cli.py) | local-check | [Account access](../brain/resources/oauth-lifecycle-and-safe-storage.md) | [#15](https://github.com/aangir14/YouTube_MCP_SE/pull/15) |
| FR-10 API usage limits | [Limit tests](../tests/unit/test_quota_and_gateway.py), [budget checks](../tests/unit/test_c22_release_guards.py) | local-check, video-to-playlist, playlist-audit | [API allowance](../brain/resources/quota-budgeting-and-caching.md) | [#15](https://github.com/aangir14/YouTube_MCP_SE/pull/15), [#22](https://github.com/aangir14/YouTube_MCP_SE/pull/22) |
| FR-11 Provider, saved data and offline mode | [Provider tests](../tests/integration/test_provider_boundary.py), [mock API](../tests/integration/test_live_provider_mock.py), [storage tests](../tests/unit/test_storage_cache_and_state.py) | local-check | [Provider design](../brain/resources/official-api-provider-design.md) | [#9](https://github.com/aangir14/YouTube_MCP_SE/pull/9), [#12](https://github.com/aangir14/YouTube_MCP_SE/pull/12), [#15](https://github.com/aangir14/YouTube_MCP_SE/pull/15) |
| FR-12 Playlist analysis and audit | [MCP analysis tests](../tests/system/test_c19_playlist_stdio.py) | playlist-audit, video-to-playlist | [Unavailable data](../brain/resources/missing-metadata-and-sparse-fixtures.md) | [#19](https://github.com/aangir14/YouTube_MCP_SE/pull/19) |

Design choices are in [design.md](design.md) and its linked ADRs. PR numbers were
checked against local Git history through `027e7b9`. The final audit is
[PR #24](https://github.com/aangir14/YouTube_MCP_SE/pull/24). They show where changes were
merged; they do not prove teammate approval. No requirement issue is linked for
these rows. This matrix describes implementation evidence, not a claim of peer approval.

## Testing requirements

| Requirement | Evidence |
| --- | --- |
| TQ-1 Unit tests | [tests/unit](../tests/unit/) |
| TQ-2 Integration tests | [tests/integration](../tests/integration/) |
| TQ-3 System tests for FR-1 to FR-5 | [Course test cases](testing.md#course-system-test-cases) |
| TQ-4 Negative and security tests | [Cases and expected results](testing.md#negative-and-security-cases) |
| TQ-5 Sample-data tests and separate live tests | [PR workflow](../.github/workflows/pr-fixture-ci.yml), [scheduled live workflow](../.github/workflows/scheduled-youtube-smoke.yml) |
| TQ-6 Reject tasks over the API allowance | [API limit tests](../tests/unit/test_quota_and_gateway.py) |
| TQ-7 Skill evaluations | [All six skill results](testing.md#skill-evaluation-results) |
| TQ-8 Bug fixes have regression tests | [Defect log](defects.md) |
| Security, safety and privacy | [Approval tests](../tests/unit/test_c18_playlist_execution.py), [account tests](../tests/unit/test_oauth_and_storage.py), [privacy checks](../tests/unit/test_c22_release_guards.py) |
| Code coverage and playlist limits | [Coverage results](testing.md#execution-results), [1,000 selection cases](../tests/unit/test_curation_constraints_and_solver.py) |
| Input formats, database and MCP messages | [Input tests](../tests/unit/test_metadata.py), [storage tests](../tests/unit/test_storage_cache_and_state.py), [server tests](../tests/system/test_mcp_stdio_harness.py) |

## Skills and notes

| Skill | Required file | Tests | Supporting note |
| --- | --- | --- | --- |
| SK-1 local-check | [SKILL.md](../skills/local-check/SKILL.md) | [Skill tests](../tests/unit/test_skills_local_check_and_brain_refine.py) | [Offline testing](../brain/resources/fixture-provider-and-ci-isolation.md) |
| SK-2 video-to-playlist | [SKILL.md](../skills/video-to-playlist/SKILL.md) | [Full workflow](../tests/system/test_c21_skills_and_demo_stdio.py) | [Showing the proposal](../brain/resources/proposal-disclosure-and-metadata-sanitization.md) |
| SK-3 brain-ingest | [SKILL.md](../skills/brain-ingest/SKILL.md) | [Skill tests](../tests/unit/test_skills_local_check_and_brain_refine.py) | [Skill format](../brain/resources/skill-format-and-upstream-specification.md) |
| SK-4 brain-refine | [SKILL.md](../skills/brain/brain-refine/SKILL.md) | [Skill tests](../tests/unit/test_skills_local_check_and_brain_refine.py) | [Note organisation](../brain/areas/verification-and-evidence.md) |
| SK-5 brain-query | [SKILL.md](../skills/brain/brain-query/SKILL.md) | [Skill tests](../tests/unit/test_skills_local_check_and_brain_refine.py) | [Skill format](../brain/resources/skill-format-and-upstream-specification.md) |
| SK-6 playlist-audit | [SKILL.md](../skills/playlist-audit/SKILL.md) | [Audit tests](../tests/system/test_c19_playlist_stdio.py) | [Missing details](../brain/resources/missing-metadata-and-sparse-fixtures.md) |

## Submission deliverable mapping

| Submission | Required item | Location |
| --- | --- | --- |
| 2 | Architecture and UML | [Design](design.md) |
| 2 | Decisions citing research notes | [ADRs](adr/) |
| 2 | brain-refine, brain-query and local-check | Skill links above |
| 2 | Updated notes, index, log and Stage 2 review | [Index](../brain/index.md), [log](../brain/log.md), [Stage 2](../brain/projects/stage-2-review.md) |
| 3 | Test suite, plan, cases and results | [Tests](../tests/), [testing report](testing.md) |
| 3 | Product skill and results | [video-to-playlist](../skills/video-to-playlist/SKILL.md), [results](testing.md#skill-evaluation-results) |
| 3 | Defect log and regression tests | [Defects](defects.md) |
| 3 | Traceability and Stage 3 review | This table; [Stage 3](../brain/projects/stage-3-review.md) |

The [testing report](testing.md#verification-scope-and-known-limitations) records
what was measured and the limits of those results.
[Repository](https://github.com/aangir14/YouTube_MCP_SE).
The final submission documents and required skill layout are in
[PR #25](https://github.com/aangir14/YouTube_MCP_SE/pull/25).
