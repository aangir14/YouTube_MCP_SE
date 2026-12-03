# FocusList final project audit

**Date** 1 December 2026 (IST) · **GitHub base** `8b090e4006c4f840e8b722c75c7eb045d175fc2c` · **Verification** final audit worktree

The course workflows and SRS extensions passed fixture verification. This audit corrected gaps in live-adapter quota enforcement, MCP input validation, the tool-reference resource and the product skill's handling of seeded proposals and partial writes. Release closure still depends on the checks listed below. [Course project statement](../../Project_1_YouTube_MCP.pdf) · [Condensed SRS](../../FocusList_SRS_Condensed.docx) · [Acceptance cases](acceptance-cases.md) · [Requirements traceability](../requirements-traceability.md)

## Course brief and SRS cross-check

| Requirement | Verified behavior and evidence |
| --- | --- |
| FR-1 similar videos and video details | URL and ID handling, fact sheet, 150-candidate ceiling, bounded searches and explained ranking. [Stdio cases](../../tests/system/test_video_discovery_stdio.py) · [Official transport mocks](../../tests/integration/test_live_provider_mock.py) |
| FR-2 similar channels | ID, handle and URL resolve over MCP. Full mock rerank tested 100 candidates and 10 recent-upload samples within 25 general units and three searches. [Stdio cases](../../tests/system/test_c17_mcp_stdio.py) · [Full limits](../../tests/integration/test_live_provider_mock.py) |
| FR-3 recommendations | Three-source demo returned unseen suggestions with explanations. The full mock consumed 200 likes, 200 subscriptions and 500 playlist positions within 40 general units and three searches. The tool discloses reductions in optional sampling. The response discloses that watch-history data is unavailable. [Recommendations tests](../../tests/unit/test_channels_recommendations_engagement.py) · [Full limits](../../tests/integration/test_live_provider_mock.py) |
| FR-4 engagement | Three-source monthly comparison, weekly comparison, channel and category counts, runtime distributions, sparse-data and provenance warnings. The demo used zero searches. [Stdio cases](../../tests/system/test_c17_mcp_stdio.py) · [Metric and timestamp cases](../../tests/unit/test_channels_recommendations_engagement.py) |
| FR-5 and SK-2 course curation | Summarised the seed, found similar videos, built the proposal, paused for approval, created 12 ordered fixture videos and analysed the playlist. Total runtime was 7,200 seconds, no item exceeded 20 minutes, and the quote was 651 general units. Reviewed action, replay, declined or invalid actions and partial recovery have separate tests. [Demo](../../scripts/demo_focuslist.py) · [Skill tests](../../tests/system/test_c21_skills_and_demo_stdio.py) |
| FR-6 and FR-8 scoring, order and study sessions | Score traces and active weights, 20 frozen seeds, deterministic ordering, channel diversity and 1,000 generated solver cases. The weighted and TF-IDF arms reproduced precision@5 0.53 and MRR 0.904166666667. [Ranking results](ranking-evaluation-c19-results.json) · [Solver tests](../../tests/unit/test_curation_constraints_and_solver.py) |
| FR-7 confirmation and recovery | Signed exact actions, expiry, tamper rejection, 15 synthetic hostile metadata scenarios, idempotent replay, restart and reconciliation, separate resume and undo approvals. A zero-call budget denial and rejected confirmation guards ran in the fixture suite. [Execution tests](../../tests/unit/test_c18_playlist_execution.py) · [Stdio recovery](../../tests/system/test_c18_playlist_stdio.py) |
| FR-9 authentication | Least-privilege reads, write-scope upgrade, revoked and expired grants, channel eligibility, cancellation, logout and purge covered through fixtures and mocked OAuth or Google service. [OAuth and storage tests](../../tests/unit/test_oauth_and_storage.py) · [Write guard tests](../../tests/unit/test_write_primitives.py) |
| FR-10 and FR-11 quota and providers | Checks reserve and charge actual official endpoint attempts before dispatch. Composite pagination and retries stay within the reservation. Pacific rollover, no-charge cache hits, purge, fault fixtures, secret checks and import boundaries passed. [Quota tests](../../tests/unit/test_quota_and_gateway.py) · [Platform ADR](../adr/ADR-006-platform-storage-quota-and-write-contracts.md) |
| FR-12 and SK-6 playlist analysis and audit | The demo analysed and audited the created playlist. The 501-position regression verified the 500-position cap, unavailable and duplicate items and 21 reads. [Stdio audit cases](../../tests/system/test_c19_playlist_stdio.py) |
| TQ-1–TQ-6 and security | Unit, mocked provider, full MCP and negative tests passed. Unknown or mistyped tool arguments produce a typed zero-charge failure. The fixture workload runs with only local loopback. [MCP boundary tests](../../tests/system/test_mcp_handshake.py) · [CI workflow](../../.github/workflows/pr-fixture-ci.yml) · [Scheduled smoke](../../.github/workflows/scheduled-youtube-smoke.yml) |

All six skills were validated. Their fixture cases cover local-check, video-to-playlist, note ingestion, note refinement, cited queries and read-only playlist audit. The independent demo connected to the real local MCP server over subprocess stdio and exercised all 14 tools, five fixed resources, the proposal resource template and both prompts. The recovery rehearsal used a synthetic write fault over stdio. No real YouTube API call or account mutation occurred.

## Defects addressed

- The provider gateway now enforces the reserved budget before each counted YouTube request. It accounts for composite calls and supplies the same upper bound to quota estimates. Batched channel reranking and a budget-aware recommendation sample keep both full-input paths within their SRS caps.
- The server publishes `focuslist://reference/tools` and regenerates the checked-in reference from the same registered schemas. Unexpected input fields are rejected before dispatch through MCP.
- The video-to-playlist helper passes the canonical seed into proposal generation. A partial execution reports confirmed writes and any remaining uncertainty. The demo command generates the synthetic two-hour scenario independently of the small default fixture library.
- The missing [Stage 2 design review](../stage-2-review.md) was recorded retrospectively. Broken local links in the plan and audit trail were repaired.

## Reproduction and results

```bash
python -m scripts.demo_focuslist
bash scripts/fixture-release-checks.sh "$(mktemp -d)"
```

The two release runs used fresh WSL2 environments with external networking blocked during the fixture workload. Package setup and the public dependency-advisory lookup ran separately.

| Gate | Python 3.11 | Python 3.12 |
| --- | ---: | ---: |
| Full fixture tests | 319 passed | 319 passed |
| Overall line coverage | 88.91% | 89.03% |
| Scoring, duration parser, solver, quota and confirmation | 98.54%, 100%, 96.69%, 93.73%, 91.83% | 98.54%, 100%, 96.69%, 93.73%, 91.83% |
| Local-check | 4.96 s | 5.17 s |
| Release benchmark gates, build, Ruff, mypy and compliance | Passed | Passed |
| Strict dependency advisory audit | No known vulnerabilities reported | No known vulnerabilities reported |

The final ranking p95 was 9.694/9.887 ms for 150 candidates across 20 runs. Cache-read p95 was 1.302/1.744 ms. Peak process memory for the 600-observation engagement run was 68.059/66.081 MB, and MCP startup took 0.787/0.844 s. The two-hour solver and proposal passed their time limits. Confirmation took 12.573/12.507 s including the simulated pacing for the 12-item action. The CLI exercise used an isolated database for doctor, quota, fixture auth login/status/logout, purge and a two-video sanitized fixture export. The local link audit checked 973 links across 56 Markdown files with zero broken.

The merged base revision's Python 3.11 and 3.12 checks passed on GitHub. This audit's code changes are verified locally in the audit worktree. [Hosted baseline run](https://github.com/aangir14/YouTube_MCP_SE/actions/runs/46612443352)

## Remaining release evidence

| Item | Observed state |
| --- | --- |
| Live YouTube smoke and Testing-mode reauthorisation | Scheduled workflow and mock guards exist. GitHub listed zero scheduled runs. Actual Google Cloud quota settings, token refresh against the approved test account and confirmed live playlist operations need the designated account and owner authorisation. |
| Interactive AI client (TBD-2) | Antigravity opened, but the desktop could not stay isolated for the demo. The independent scripted stdio client passed. |
| Relevance decision (TBD-4) | Precision@5 is 0.53 against the provisional 0.60 target. The comparison remains reproducible and the decision on target and weights remains open. |
| Repository governance | The authenticated GitHub checks returned three collaborators, zero issues and zero milestones. The branch endpoint reported `main` as unprotected. Review endpoints for PRs 15, 18, 22 and 23 returned no submitted reviews. The audit changes also need teammate review, including both peers for the OAuth-transport change. |
| Licence and release | GitHub returned no licence file and the remote tag list was empty. The MIT package metadata remains provisional under TBD-5. Owner approval, a reviewed release commit and the agreed tag and submission links remain open. [Licensing record](../licenses/README.md) |
