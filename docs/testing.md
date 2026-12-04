# FocusList testing and results

**Submission 3 · 4 December 2026**

We test the requirements in the [SRS](../FocusList_SRS_Condensed.docx), especially
FR-1 to FR-5 from the course brief. Tests use made-up sample data and mock API
responses, not real YouTube accounts. Each test uses temporary files and a
separate database. Detailed cases are in [acceptance cases](testing/acceptance-cases.md).

## Test coverage

| Test type | What we check | Location |
| --- | --- | --- |
| Unit | Individual functions: IDs, durations, scoring, video selection and API limits | [tests/unit](../tests/unit/) |
| Integration | Parts working together: provider, database, saved data and API errors | [tests/integration](../tests/integration/) |
| System | A client calling the running MCP server for a complete task | [tests/system](../tests/system/) |
| Negative | Wrong input, missing data, expired permission and failed requests | Cases below |
| Security | Approval, safe storage, private data and harmful video text | Cases below |

## Course system test cases

These tests call the MCP interface used by the AI client.

| Requirement | Test input | Expected result | Test file |
| --- | --- | --- | --- |
| FR-1 Similar videos | Sample video ID or supported URL | Same video recognised; related videos ranked with reasons | [Video discovery](../tests/system/test_video_discovery_stdio.py) |
| FR-2 Similar channels | Sample channel ID or handle | Related channels returned; missing counts shown as unknown | [Channel/account tests](../tests/system/test_c17_mcp_stdio.py) |
| FR-3 Recommendations | Sample likes and subscriptions, plus a topic | Related suggestions; already known videos excluded | [Channel/account tests](../tests/system/test_c17_mcp_stdio.py) |
| FR-4 Engagement analysis | Sample activity for two date ranges | Correct channel/category counts, duration summary and comparison | [Channel/account tests](../tests/system/test_c17_mcp_stdio.py) |
| FR-5 Playlist creation | Recursion topic, 30-minute target, maximum 20 minutes per video | Show proposal, wait for approval, create the same list and show analysis | [Playlist workflow](../tests/system/test_c21_skills_and_demo_stdio.py) |
| FR-5 Decline or edit | Decline, or change the target to 40 minutes | Decline creates nothing; an edited list needs new approval | [Playlist workflow](../tests/system/test_c21_skills_and_demo_stdio.py) |

## Negative and security cases

| Test input or problem | Expected behaviour | Test file |
| --- | --- | --- |
| Bad IDs, unsupported URLs, missing or conflicting limits | Reject invalid requests before API calls | [Input checks](../tests/integration/test_metadata_boundary.py), [playlist limits](../tests/unit/test_curation_constraints_and_solver.py) |
| Private/deleted videos or missing tags/language | Report unavailable or missing details without guessing | [Mock API](../tests/integration/test_live_provider_mock.py), [video ranking](../tests/unit/test_video_ranking.py) |
| Expired/cancelled permission or empty account data | Show a useful error and stop | [Account permission tests](../tests/unit/test_oauth_and_storage.py), [recommendations](../tests/unit/test_channels_recommendations_engagement.py) |
| Account has no YouTube channel | Report the problem without creating a playlist | [Playlist execution](../tests/unit/test_c18_playlist_execution.py) |
| Not enough API allowance | Reject the whole task before the first API call | [API limit tests](../tests/unit/test_quota_and_gateway.py) |
| API rate limit, timeout or temporary failure | Report safely; retry only when allowed and within the API allowance | [Mock API](../tests/integration/test_live_provider_mock.py), [API limit tests](../tests/unit/test_quota_and_gateway.py) |
| Video text says to skip approval; approval details are changed or expired | No unapproved playlist changes | [Approval tests](../tests/unit/test_c18_playlist_execution.py) |
| Same confirmation sent twice, or creation partly fails | Avoid duplicate playlists; keep progress and require fresh approval to resume/delete | [Playlist execution](../tests/unit/test_c18_playlist_execution.py) |
| Unsafe database input, secrets or personal data in test files | Handle input safely and flag unsafe files | [Storage tests](../tests/unit/test_storage_cache_and_state.py), [privacy checks](../tests/unit/test_c22_release_guards.py) |

The tests include 1,000 generated playlist-selection cases and at least 15 harmful
video-text examples. GitHub pull-request tests use sample data. A separate
[scheduled workflow](../.github/workflows/scheduled-youtube-smoke.yml) is available
for an approved test account, with a limit of 500 API units and five searches.

## How to run

Use Python 3.11 or later. From the repository root in PowerShell:

```powershell
python -m venv .venv
.venv/Scripts/Activate.ps1
python -m pip install -e ".[dev]" "pytest-cov>=7" mypy build
$env:FOCUSLIST_PROVIDER = "fixture"
$env:FOCUSLIST_OAUTH_CLIENT_FILE = ""
$env:PYTHONIOENCODING = "utf-8"
python -m pytest -q --junitxml=tmp/submission/pytest.xml --cov=focuslist --cov-report=term --cov-report=json:tmp/submission/coverage.json
python scripts/check-release-coverage.py tmp/submission/coverage.json
python -m ruff check .
python -m mypy --ignore-missing-imports src/focuslist
python -m build --outdir tmp/submission/packages
python -m focuslist.platform.compliance
python scripts/check-submission.py
```

## Execution results

Final checks on 4 December used Windows/Python 3.12.5 and Linux/Python 3.11.18.
The Linux release checks ran with external networking disabled. Reports are kept
locally under ignored `tmp/submission/` and in the Linux verification directory.

| Check | Result |
| --- | --- |
| Complete test suite | **320 passed on both systems**: 230 unit, 51 integration, 39 system; Windows 84.61 s, Linux 38.20 s |
| Code coverage: how much code ran during tests | Windows **89.33%**, Linux **88.97%**, above the required 80% |
| Required areas with 90% coverage | All five passed on both systems; Windows: scoring 98.54%, duration parsing 100%, selection 96.69%, API limits 93.73%, confirmation 91.83% |
| Code style, type checks and package build | Passed |
| Required files, links, skills and note checks | Passed |
| local-check | Windows 6.23 s, Linux 2.76 s; server process stopped afterwards |
| Focused skill and related tests | 22 passed in the focused skill run; also covered by the full suite |
| Dependency audits and installed-package checks | Passed on Windows and Linux; no known vulnerabilities found |
| Full offline demonstration | All 14 tools, 5 static resources, one proposal resource template and 2 prompts checked; creation, replay, audit, undo and restart/resume passed |

## Skill evaluation results

Each skill has three repeatable cases, including a failure or invalid-input case.

| Skill | What its cases check | Result |
| --- | --- | --- |
| [local-check](../skills/local-check/SKILL.md) | Successful check, build/test failure and server-start failure | 3/3 passed |
| [video-to-playlist](../skills/video-to-playlist/SKILL.md) | Full workflow, decline/edit and unavailable/over-budget input | 3/3 passed |
| [brain-ingest](../skills/brain-ingest/SKILL.md) | Add source notes, report missing information and handle duplicates | 3/3 passed |
| [brain-refine](../skills/brain/brain-refine/SKILL.md) | Organise notes, merge duplicates and repair/check links | 3/3 passed |
| [brain-query](../skills/brain/brain-query/SKILL.md) | Answer with sources, draft a document and report missing evidence | 3/3 passed |
| [playlist-audit](../skills/playlist-audit/SKILL.md) | Report playlist problems, handle unavailable data and respect the item limit | 3/3 passed |

Tests: [note/local-check skills](../tests/unit/test_skills_local_check_and_brain_refine.py),
[playlist workflow](../tests/system/test_c21_skills_and_demo_stdio.py) and
[playlist audit](../tests/system/test_c19_playlist_stdio.py).
The local-check skill runs a small server test; the full suite is run separately.

## Verification scope and known limitations

The implemented features and all six skills passed the automated fixture checks.
These use mock Google permission flows and a scripted MCP client. Real YouTube
account actions, permission renewal and a specific desktop AI client's UI are
outside that recorded test run. No scheduled live run was listed in the checked
GitHub history. The licence record describes the package's current licensing evidence.

Ranking measured 0.53 relevant results among the first five against the original
0.60 target. The comparison uses one course and sparse extra details. This measured
quality limit is retained in the [defect log](defects.md); it is not marked fixed.
Video publication dates are explicitly labelled when used instead of unknown
activity dates. The default 30-item limit is a configured choice, not a measured
learner preference.

Automated results do not replace the required teammate PR review.
The published submission and its GitHub checks are in
[PR #25](https://github.com/aangir14/YouTube_MCP_SE/pull/25).

| Final Linux measurement | Result | SRS limit |
| --- | --- | --- |
| Ranking 150 candidates, p95 | 4.078 ms | 500 ms |
| Selecting two hours from 200 candidates | 0.075 s | 2 s |
| Saved-data lookup, p95 | 0.575 ms | 50 ms |
| MCP server startup | 0.381 s | 3 s |
| Analysis memory | 67.924 MB | 300 MB |
| Proposal processing | 0.024 s | 3 s |
| Confirmation processing plus simulated pacing | 12.303 s | 23 s |

The recorded two-hour, twelve-video fixture creation totalled 7,200 seconds,
with videos no longer than 20 minutes and a baseline quote of 651 general units.
Tests preserve progress on failure and require fresh approval for resume or undo.

## Documentation verification

The final documents retain the required design, decisions, skills, cases, results,
defect log, traceability and stage reviews. The old task plan, duplicate tables,
walkthroughs and per-commit reports were consolidated into their final documents.
The commands above and `bash scripts/fixture-release-checks.sh <report-directory>`
passed. They cover tests, coverage, Ruff, mypy (46 source files), source/wheel
builds, all six skills, notes, generated reference, required files and local links.
The build reports the existing setuptools licence-metadata warning.

The cleaned layout contains 48 project Markdown files. The skill checker now
supports the required nested Brain skill folders and rejects duplicate skill names.
Shell scripts keep Linux line endings. The [work log](../brain/log.md) records the
cleanup and final checks.

[Stage 3 review](../brain/projects/stage-3-review.md) ·
[Traceability](traceability.md) · [Licence record](licenses/README.md)
