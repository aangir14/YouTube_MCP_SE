# C22 release verification

**Owner** Harshil Srivastav · **Verified** 1 December 2026 (IST) · **Base** `d2092c6f4088555bca1c0b0651747109f816885b` (C21 on `main`)

[C22 plan](../../FocusList_Commit_Plan.md#c22-close-ci-verification-and-prepare-the-release) · [SRS](../../FocusList_SRS_Condensed.docx) · [Course brief](../../Project_1_YouTube_MCP.pdf) · [Traceability](../requirements-traceability.md#c22-release-evidence) · [Acceptance cases](acceptance-cases.md#qa-release)

## Legacy C31 · fixture CI and scheduled smoke

Two fresh local clones of the pulled Git base received the C22 working-tree changes. Both checks used WSL2 x86-64, an isolated home and fixture database, an empty OAuth file setting, and a Linux network namespace with loopback only and no default route. Package installation and the public advisory lookup ran outside the namespace. No live YouTube call occurred.

| Check | Python 3.11.18 | Python 3.12.13 |
| --- | ---: | ---: |
| Clean clone and tool setup, with a warm local package cache | 5.29 s | 5.29 s |
| Full unit, integration and MCP stdio suite | 314 passed in 37.99 s | 314 passed in 44.33 s |
| SK-1 offline local-check and subprocess cleanup | 3.01 s, pass | 2.94 s, pass |
| Wheel and source archive, Ruff, mypy, MCP parity and vault validation | Pass | Pass |
| Installed dependency consistency and public advisory audit | Pass, zero known vulnerabilities reported | Pass, zero known vulnerabilities reported |

The 1,000 synthetic solver property cases ran within each fixture suite. The final [skill inventory](../../src/focuslist/skills/validator.py) found all six with three fixture evaluations each. SK-1/3/4/5 use the [local and Second Brain evaluations](../../tests/unit/test_skills_local_check_and_brain_refine.py). SK-2 uses the [five-step real stdio demo](../../tests/system/test_c21_skills_and_demo_stdio.py). SK-6 uses the [capped audit stdio evaluations](../../tests/system/test_c19_playlist_stdio.py). The [C22 tests](../../tests/unit/test_c22_release_guards.py) verify the scheduled trigger and grant conditions, both quota-cap denials before any provider read or write, synthetic privacy canaries and direct-provider scoring/accounting.

| Line coverage | Minimum | Python 3.11.18 | Python 3.12.13 |
| --- | ---: | ---: | ---: |
| Overall, including Python subprocesses | 80% | 88.04% (6,103/6,932) | 88.16% (6,111/6,932) |
| Shared scoring module | 90% | 98.54% (135/137) | 98.54% (135/137) |
| ISO-8601 duration parser | 90% | 100% (7/7) | 100% (7/7) |
| Playlist solver module | 90% | 96.69% (263/272) | 96.69% (263/272) |
| Quota module | 90% | 93.81% (288/307) | 93.81% (288/307) |
| Confirmation, approval and execution modules combined | 90% | 91.83% (326/355) | 91.83% (326/355) |

The [PR workflow](../../.github/workflows/pr-fixture-ci.yml) uses read-only repository permissions, an Ubuntu Python 3.11/3.12 matrix, and an offline workload with loopback for local mocks. It archives packages, dependency inventory and advisory results, JUnit, coverage, compliance and benchmark reports. Advisory auditing checks the exact resolved dependencies against the public feed. `actionlint` 1.7.12 and `bash -n scripts/fixture-release-checks.sh` passed locally.

The first hosted run passed the fixture workload on both versions. The Python 3.11 audit flagged the runner's preinstalled `setuptools==79.0.1`, including a duplicate advisory entry. The follow-up uses a fresh virtual environment and requires setuptools 84.1.0 or later for both CI and source builds. The strict audit still checks setuptools and reports affected packages in the job log. [First hosted run](https://github.com/aangir14/YouTube_MCP_SE/actions/runs/46611031801) · [Python 3.11 audit artifact](https://github.com/aangir14/YouTube_MCP_SE/actions/runs/46611031801/artifacts/15469315328)

The [scheduled workflow](../../.github/workflows/scheduled-youtube-smoke.yml) uses read-only repository permissions, one dedicated GitHub environment and an owner opt-in. The fixed read sequence reserves two general units and one search. Offline mocks confirmed three attempts, zero writes, and zero provider calls when either cap denies the plan. The 500-general-unit and five-search ceilings are application limits. Google's published defaults were checked on 30 November 2026 IST. The approved project's actual quota configuration and the first real scheduled result remain pending under TBD-7 and TBD-11. [Official quota calculator](https://developers.google.com/youtube/data/determine_quota_cost) · [Configuration and reauthorisation runbook](../developer-guide.md#scheduled-smoke-and-reauthorisation)

## Legacy C36 · release and benchmarks

| Synthetic benchmark | SRS limit | Python 3.11.18 | Python 3.12.13 |
| --- | ---: | ---: | ---: |
| Rank 150 candidates, p95 over 20 runs | 500 ms | 4.267 ms | 3.962 ms |
| Select 120 minutes from 200 candidates | 2 s | 0.077 s | 0.080 s |
| Read an SQLite cache entry, p95 over 100 lookups | 50 ms | 0.622 ms | 0.587 ms |
| Launch the fixture server and initialise a real MCP stdio session | 3 s | 0.386 s | 0.443 s |
| Peak process RSS for 200 likes, 200 subscriptions and 200 playlist entries | 300 MB | 68.125 MB | 65.827 MB |
| Proposal processing with fixture reads | 3 s | 0.023 s | 0.017 s |
| 12-item confirmation processing plus 12 seconds of simulated pacing | 23 s | 12.351 s | 12.234 s |

The confirmation produced 13 fixture writes, including playlist creation. The response time uses measured local processing and adds the fake-clock pacing separately. Benchmark setup and limits are in [benchmark_release.py](../../scripts/benchmark_release.py). These are local WSL2 values. The SRS requires a separate hosted Ubuntu benchmark result.

The [frozen relevance comparison](ranking-evaluation-c19-results.json) reproduced byte for byte. Both rankers used 20 seeds and identical candidates per seed, with precision@5 `0.5300` and MRR `0.904166666667`. Weighted precision remains `0.07` below the provisional `0.60` target under TBD-4.

The checked-in [MCP reference](../reference/mcp-reference.md) matched fixture-server generation on both versions. It contains the input and declared output schemas for the 14 tools, four fixed resources, the proposal template, and both prompts with their argument requirements. Help exited successfully for `focuslist`, `serve`, `doctor`, `quota`, `purge`, `record-fixtures`, `auth`, and `auth login/status/logout`. The recorder's mocked live denial produced no calls or export, and a fixture export wrote the three expected files.

Release materials include the [quick start](../../README.md), [learner guide](../user-guide.md), [developer and provider guide](../developer-guide.md), [privacy notice](../privacy.md), [licensing record](../licenses/README.md), and [changelog](../../CHANGELOG.md). The scripted fixture rehearsal and documented handoff cover the [read-side checks](c20-readiness-and-brain-ingest-evidence.md) and the [five-step curation demo](../curation-demo-runbook.md). The [Stage 3 review](../stage-3-review.md) and [Stage 4 review](../stage-4-review.md) retain their earlier findings.

### Reproduction

```bash
export FOCUSLIST_PROVIDER=fixture FOCUSLIST_OAUTH_CLIENT_FILE=
bash scripts/fixture-release-checks.sh "$(mktemp -d)"
python -m focuslist.discovery.evaluate_ranking \
  --manifest docs/testing/ranking-evaluation-seeds.json --output /tmp/focuslist-ranked.json
cmp /tmp/focuslist-ranked.json docs/testing/ranking-evaluation-c19-results.json
```

Use the [developer setup](../developer-guide.md#offline-development) for tool installation and the hosted workflow for the network namespace and artifact collection.

## Release status

| Gate | Status |
| --- | --- |
| Hosted fixture CI and SRS hosted Ubuntu performance evidence | Both hosted fixture workloads, including benchmarks, passed in run 12. The Python 3.11 dependency audit failed there. It passed on both versions along with the full fixture suite in [run 13](https://github.com/aangir14/YouTube_MCP_SE/actions/runs/46612443352), before [PR #23](https://github.com/aangir14/YouTube_MCP_SE/pull/23) merged. |
| Teammate review | Pending for C22. GitHub review queries for upstream PRs [#16](https://github.com/aangir14/YouTube_MCP_SE/pull/16), [#17](https://github.com/aangir14/YouTube_MCP_SE/pull/17), [#18](https://github.com/aangir14/YouTube_MCP_SE/pull/18), [#19](https://github.com/aangir14/YouTube_MCP_SE/pull/19), [#20](https://github.com/aangir14/YouTube_MCP_SE/pull/20) and [#21](https://github.com/aangir14/YouTube_MCP_SE/pull/21) returned no submitted review records. The merge history and local stage notes do not verify approvals. |
| Approved scheduled smoke and actual Cloud quota | Pending owner approval, protected environment, dedicated OAuth grant, Cloud Console quota verification and real scheduled result. No test-account credentials were used and no live quota was spent. |
| Actual desktop demo and Testing-mode reauthorisation | Pending a designated client and approved learner test account. Scripted MCP stdio and mocked auth flows passed locally. |
| Release publishing | TBD-5 licence and course submission confirmation remain pending. The build reports the provisional package version `0.1.0` and the existing setuptools licence-metadata deprecation. Local and remote tag lists were empty at verification. Apply the course/team tag convention only after the reviewed release reaches `main` and the owner authorises it. |
