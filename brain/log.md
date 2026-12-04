# FocusList work log

This log records project delivery and development checks. The development notes
include significant AI-assisted sessions, as required by section 6.5 of the
[SRS](../FocusList_SRS_Condensed.docx). They list the responsible team member, work and checks.

## Project delivery

All 22 delivery entries are included below. Owners and dates come from each
linked implementation commit in Git, rather than the old schedule. Dates use IST.

| ID | Commit date | Work | Owner | Commit |
| --- | --- | --- | --- | --- |
| C01 | 19 Nov 2026 | Repository workflow and review templates | Harshil Srivastav | [bd2b100](https://github.com/aangir14/YouTube_MCP_SE/commit/bd2b100ed77fdbd06e8b776d67dcd8cba14837b0) |
| C02 | 19 Nov 2026 | Requirements mapping and acceptance cases | Harshil Srivastav | [c134034](https://github.com/aangir14/YouTube_MCP_SE/commit/c13403403b1e45f8192a222b89c834855c423c2e) |
| C03 | 19 Nov 2026 | SRS and playlist examples | Ayush Patel | [b6e81fd](https://github.com/aangir14/YouTube_MCP_SE/commit/b6e81fd347b70ac2fe95348e4d536011560609fb) |
| C04 | 20 Nov 2026 | Platform research notes and Second Brain setup | Aangir Doshi | [646fae7](https://github.com/aangir14/YouTube_MCP_SE/commit/646fae7184c31dcce2152240a41cf897cfb67d9c) |
| C05 | 22 Nov 2026 | Discovery and analytics research | Harshil Srivastav | [aa714f5](https://github.com/aangir14/YouTube_MCP_SE/commit/aa714f5c5b3619915be63752a80ed7ff26740236) |
| C06 | 24 Nov 2026 | Curation/skill research and Stage 1 review | Ayush Patel | [40719c1](https://github.com/aangir14/YouTube_MCP_SE/commit/40719c1691dd71089dad5d86c73244d2d2375434) |
| C07 | 25 Nov 2026 | Initial Python package, MCP server and CLI | Aangir Doshi | [6de612d](https://github.com/aangir14/YouTube_MCP_SE/commit/6de612df0fc1362ef6a4179584f01728e3c95222) |
| C08 | 25 Nov 2026 | Ranking design and evaluation dataset | Harshil Srivastav | [478e930](https://github.com/aangir14/YouTube_MCP_SE/commit/478e930b6886b327a81905f07fa73748fdbb1bfd) |
| C09 | 25 Nov 2026 | Playlist approval and recovery design | Ayush Patel | [6c40ab3](https://github.com/aangir14/YouTube_MCP_SE/commit/6c40ab38ef3ed59536965685d67ec90e3d246638) |
| C10 | 25 Nov 2026 | Sample providers, simulated failures and MCP test client | Aangir Doshi | [6a57d66](https://github.com/aangir14/YouTube_MCP_SE/commit/6a57d66a76a73c2f24fb905d7f77a8f5a1da5bde) |
| C11 | 25 Nov 2026 | ID, duration, language and date validation | Harshil Srivastav | [9e7892f](https://github.com/aangir14/YouTube_MCP_SE/commit/9e7892f8c46aff4dfe88edb97fd6f3035ed69b94) |
| C12 | 25 Nov 2026 | Playlist constraints and duration selection | Ayush Patel | [4c54bf3](https://github.com/aangir14/YouTube_MCP_SE/commit/4c54bf3e78056948276ea4c4b9ddcec9ea04b098) |
| C13 | 25 Nov 2026 | Official YouTube read provider | Aangir Doshi | [df5c85e](https://github.com/aangir14/YouTube_MCP_SE/commit/df5c85e9666cdd82a3cc0583d8b1c10e43551495) |
| C14 | 26 Nov 2026 | Video details and similar-video ranking | Harshil Srivastav | [bd4a3c1](https://github.com/aangir14/YouTube_MCP_SE/commit/bd4a3c12b0ff7db4e445f4c0b71c88cd1c644e53) |
| C15 | 26 Nov 2026 | Read-only playlist proposals | Ayush Patel | [c9fa9a0](https://github.com/aangir14/YouTube_MCP_SE/commit/c9fa9a0f70d253f07ebbf24d54ee09db299981b0) |
| C16 | 27 Nov 2026 | Storage, API allowance, permission and offline checks | Aangir Doshi | [75a5a56](https://github.com/aangir14/YouTube_MCP_SE/commit/75a5a56ebcf4326459d964cbe36e5453c59c2e33) |
| C17 | 27 Nov 2026 | Similar channels, recommendations and engagement analysis | Ayush Patel | [a179a7b](https://github.com/aangir14/YouTube_MCP_SE/commit/a179a7bbf03d407bf5066b9e3f8af041d590c03e) |
| C18 | 28 Nov 2026 | Playlist ordering, approval, creation and recovery | Harshil Srivastav | [f5efe08](https://github.com/aangir14/YouTube_MCP_SE/commit/f5efe08ce43bfe0c2ecafaa3c6cad83b8b02d34c) |
| C19 | 29 Nov 2026 | Ranking explanations, evaluation and playlist audit | Harshil Srivastav | [7fa5063](https://github.com/aangir14/YouTube_MCP_SE/commit/7fa50637557ad3c43a360d6f6ed269f8ec30f0fe) |
| C20 | 30 Nov 2026 | brain-ingest and read-feature checks | Aangir Doshi | [e3324ef](https://github.com/aangir14/YouTube_MCP_SE/commit/e3324efae4cf7580e29a167b813b4b3cadcf2aac) |
| C21 | 30 Nov 2026 | video-to-playlist, brain-query and workflow demonstration | Ayush Patel | [5870752](https://github.com/aangir14/YouTube_MCP_SE/commit/58707529126f2b227a739b0b82cfd0840a2d851a) |
| C22 | 1 Dec 2026 | Final fixture verification, coverage and release documents | Harshil Srivastav | [58abb06](https://github.com/aangir14/YouTube_MCP_SE/commit/58abb06aff17e973dd59cd5cdbd97948bdbf12d6) |

### Additional recorded contributions

These include follow-up commits and the initial repository commit. The final
audit is included in the latest main-branch base used for this verification.

| Date | Work | Author | Commit |
| --- | --- | --- | --- |
| 17 Nov 2026 | Initial repository commit | Aangir Doshi | [766b358](https://github.com/aangir14/YouTube_MCP_SE/commit/766b358fa4b9e8a8866cac813c80581939f3f536) |
| 25 Nov 2026 | MCP dependency compatibility fix | Ayush Patel | [0cb3ab0](https://github.com/aangir14/YouTube_MCP_SE/commit/0cb3ab0a12144eb509b50f96dfe85c89538f4b70) |
| 26 Nov 2026 | Delivery-status documentation update | Ayush Patel | [619a4bc](https://github.com/aangir14/YouTube_MCP_SE/commit/619a4bcb646f926bd34f626f8c4022737d7dc899) |
| 27 Nov 2026 | C17 session documentation | Ayush Patel | [21027fe](https://github.com/aangir14/YouTube_MCP_SE/commit/21027feb002442d60eb51189a8914e109f8e8312) |
| 28 Nov 2026 | C16/C17 GitHub checks and type-check repair | Harshil Srivastav | [7f6fb08](https://github.com/aangir14/YouTube_MCP_SE/commit/7f6fb0837d4536e114bae5136aaa7ab6743ecf36) |
| 1 Dec 2026 | Build-dependency and CI audit fix | Harshil Srivastav | [a11a161](https://github.com/aangir14/YouTube_MCP_SE/commit/a11a161f9615e7f5eca1cef9b6e21f313111c2fd) |
| 1 Dec 2026 | Final project audit and workflow fixes | Harshil Srivastav | [e5aabea](https://github.com/aangir14/YouTube_MCP_SE/commit/e5aabea7c88546a7b97e079a186888dfacc3dad4) |

The first repository commit was Aangir's; the later C01 workflow commit was
Harshil's. These are separate contributions.

[Stage reviews](index.md#stage-reviews-and-ongoing-work) · [ADRs](../docs/adr/) ·
[Tests and results](../docs/testing.md)

## Development notes

These records retain dates, responsible people, work and checks from the earlier
AI-assisted session log. They are written as ordinary project notes.

### Session C16-S01: Platform Storage, Quota, OAuth, Write Primitives, Skills, and Opening CI Gate

**27 November 2026 · Aangir Doshi**

Added storage, API usage checks, Google permission handling, protected playlist operations,
local-check, brain-refine and the first offline GitHub checks (FR-9–FR-11). Recorded 231
passing sample-data tests, clean Ruff and local-check in 15.27 s.
[Evidence](../docs/testing.md#execution-results) ·
[ADR-006](../docs/adr/ADR-006-platform-storage-quota-and-write-contracts.md)

### Session C07-S01: Scaffold the Python MCP Service

**25 November 2026 · Aangir Doshi**

Set up the Python package, MCP server, CLI, shared data types and sample providers. Kept
Google imports in `platform/` and diagnostics separate from MCP output. Recorded 33 passing
tests, clean Ruff, server handshake and secret checks.
[ADR-001](../docs/adr/ADR-001-service-architecture-and-contracts.md)

### Session C04-S01: Second Brain Layout & Platform Research Notes

**20 November 2026 · Aangir Doshi**

Created the note folders, index, log and four platform research notes, plus the licence
record. Linked the SRS and test cases. Note fields, links and secret checks passed. [Research
index](index.md#research-notes)

### Session C06-S01: Curation Research Notes, Skill Upstream Specification, and Stage 1 Review

**24 November 2026 · Ayush Patel**

Added four playlist/skill research notes and the Stage 1 review. Recorded skill format rules
and the SRS decisions. Note fields, links and secret checks passed. [Stage 1
review](../docs/stage-1-review.md)

### Session C05-S01: Discovery and Analytics Evidence

**22 November 2026 · Harshil Srivastav**

Added four notes on video ranking, missing details, activity dates and evaluation. Checked
source links, note fields and worked calculations against the SRS and course brief. Harshil
reported teammate approval; no C05 PR existed at that check. Actual like dates stayed
unverified. These were research checks, not live API or completed product tests. [C05 delivery
record](log.md#project-delivery)

### Session C08-S01: Discovery and Ranking Design

**25 November 2026 · Harshil Srivastav**

Wrote ADR-002 and fixed 20 public starting videos with 380 judged candidate pairs for a fair
ranking comparison. Checked IDs, labels, calculations and links. After C07 merged, 33
sample-data tests and Ruff passed. [Evaluation method](../docs/testing/ranking-evaluation.md)
· [ADR-002](../docs/adr/ADR-002-discovery-analytics-and-ranking-evaluation.md)

### Session C11-S01: Shared Metadata Normalisation

**25 November 2026 · Harshil Srivastav**

Added shared ID, duration, language and date handling; invalid IDs stop before provider calls.
Found recommendation weights that differed from the SRS, later corrected in C17. Recorded 145
passing tests, clean Ruff and spacing checks. [Caller
guide](../docs/developer-guide.md#input-formats)

### Session C09-S01: Playlist Action Lifecycle and Threat Model

**25 November 2026 · Ayush Patel**

Defined playlist approval, token checks, partial failure, resume and undo in ADR-004,
including eight security risks and their checks. Recorded 33 passing tests, clean Ruff and
valid links. [ADR-004](../docs/adr/ADR-004-playlist-action-lifecycle-and-threat-model.md)

### Session C14-S01: Video Details and Similarity

**26 November 2026 · Harshil Srivastav**

Delivered video details and similar-video ranking. Fixed candidate lookup and visibility
handling so the service respects retrieval limits and excludes unsuitable videos. Recorded 190
passing tests, clean Ruff and spacing checks, with no live API calls.
[Evidence](../docs/testing.md#course-system-test-cases)

### Session C17-S01: Channels Recommendations and Engagement

**28 November 2026 · Ayush Patel**

Added similar channels, recommendations and engagement analysis (FR-2–FR-4), with MCP tests.
Corrected recommendation weights to 0.60/0.15/0.15/0.10 and kept activity dates separate from
publication dates. Recorded 235 passing tests and clean Ruff. [MCP
tests](../tests/system/test_c17_mcp_stdio.py)

### Session C16–C17 Fixture CI Audit

**28 November 2026 · Harshil Srivastav**

Reviewed merged C16/C17, repaired GitHub setup and type-check failures, and recorded API usage
problems. [Audit record](../docs/defects.md#existing-bug-prevention-tests)

### Session C18 Playlist Approval and Recovery

**28 November 2026 · Harshil Srivastav**

Added ordering, exact-playlist approval, creation, resume and undo (FR-5, FR-7, FR-8).
Recorded 282 passing offline tests on both Linux Python versions, including harmful video
text, rejected budgets and restarts.
[Evidence](../docs/testing.md#negative-and-security-cases)

### Session C19 Ranking Evidence and Playlist Audit

**29 November 2026 · Harshil Srivastav**

Added shared ranking explanations and playlist analysis/audit. Recorded 296 tests passing on
both Linux Python versions. Both ranking methods scored 0.53 precision@5 and 0.904166666667
MRR; the 0.60 target remained unmet. A 501-item sample stopped at 500 with 21 reads and zero
writes. [Evidence](../docs/testing/ranking-evaluation.md#results)

### Session C20 `brain-ingest` and Read-Side Readiness

**30 November 2026 · Aangir Doshi**

Delivered brain-ingest with three cases, checked read tools through MCP and recorded the
testing review. Recorded 28 targeted passing tests and the same ranking results; local ranking
p95 was 17.501 ms. [Evidence](../docs/testing.md#skill-evaluation-results)

### Session C21 Product Skills (`SK-2`, `SK-5`) and Curation Demo

**30 November 2026 · Ayush Patel**

Delivered video-to-playlist and brain-query, each with three passing cases. The playlist tests
check a real pause before approval, decline/edit and invalid or over-budget input. All six
skills were present. [Evidence](../docs/testing.md#skill-evaluation-results) · [Demo
runbook](../docs/user-guide.md#create-or-recover-a-playlist)

### Session C22 Fixture CI and Release Verification

**1 December 2026 · Harshil Srivastav**

Added final offline checks, coverage limits, a separate opt-in live workflow, benchmarks and
release documents. Repaired note links and a bad text encoding. Recorded 314 tests passing on
Linux Python 3.11 and 3.12 without external network access; skill and coverage checks passed.
[Evidence](../docs/testing.md#execution-results)

### Session Submission 2 and 3 readiness

**4 December 2026 · Requesting team member**

Read the SRS, course brief and repository instructions. Added missing design/UML, testing, defect and
traceability documents, review notes and ADR source links. Moved the two brain skills to the
required folders. An initial run had three failures from empty old folders; removing them
fixed the issue. The final run passed 315 tests with 88.46% coverage; all required areas
exceeded 90%. Build, code checks, skills, notes, local-check and diagrams passed. [Test
record](../docs/testing.md#execution-results) · [delivery record](log.md#project-delivery)

### Session Submission document simplification

**4 December 2026 · Requesting team member**

Shortened the nine added documents and simplified all four diagrams for the viva. Kept
required content and actual results. File/link, skill/note and server checks passed;
local-check took 6.88 s. Diagrams were generated and visually checked. Product code was
unchanged, so the earlier full test run was not repeated. [Test
record](../docs/testing.md#execution-results)

### Session Full Second Brain simplification

**4 December 2026 · Requesting team member**

Reviewed all 19 Markdown files. Shortened research notes, README, index and log; kept all 13
source notes, original authors/dates, sources, requirement links and stage reviews. Corrected
old development summaries using existing code and recorded tests, including recommendation
weights and the separate search allowance. Verification scope is retained with the results.
Current checks are recorded in [the test record](../docs/testing.md#execution-results).

All 22 focused checks passed in 13.15 s. File, note, skill and link checks passed; local-check
took 6.30 s and stopped its server. Four questions returned existing source notes with no
YouTube calls. The earlier full test result was not rerun.

### Session Final documentation cleanup

**4 December 2026 · Requesting team member**

Completed the final documentation cleanup. Consolidated 16 old plans, repeated reports and
walkthroughs into the final design, testing, user guide, traceability and work record. Kept
all submission files, seven implemented ADRs, stage reviews, six skills and source notes.
Repaired links and kept measured limits factual.

[Final checks](../docs/testing.md#documentation-verification)

**Completed and verified:** 4 December 2026. Full fixture pytest passed 315 tests
in 81.34 s with 88.46% coverage and all five required 90% areas. Nine focused
catalog/handshake checks also passed. Ruff, mypy, source/wheel build, compliance,
all six skills, required files and local links passed. Local-check took 6.31 s and
stopped its server. All 67 checked heading links were valid; `git diff --check`
reported no spacing errors. The final layout has 48 Markdown files rather than 64.

### Contribution record correction

**4 December 2026 · Team documentation update**

Expanded the delivery table from 12 entries to all 22. Corrected C01 ownership
and used actual Git authors and IST commit dates. Added the follow-up commits,
including Harshil's CI, build and final-audit work. Kept the required session
history in plain language and removed repeated tool names.

Checked table rows against `git show` and checked document links and note metadata.
This edit changes the record only, not Git authors or product code.

### Final verification and publication

**4 December 2026 · Team documentation update**

Integrated the final-audit changes from GitHub main (`027e7b9`) before the final
submission checks. Preserved the simplified documents and verified contributor
credits. Consolidated the upstream duplicate Stage 2/audit reports into the
existing stage note and testing report. The added code covers quota admission,
MCP input validation, tool-reference exposure and seeded/partial playlist flows.

[Verification results](../docs/testing.md#documentation-verification)

**Completed and verified:** full fixture tests passed on Windows/Python 3.12.5
(320 tests, 84.61 s, 89.33% coverage) and Linux/Python 3.11.18 (320 tests, 38.20 s,
88.97% coverage). Linux checks ran without external networking. Both passed
`scripts/check-release-coverage.py`, Ruff, mypy, package builds and compliance.
`scripts/fixture-release-checks.sh` also passed all performance limits and the
submission file/link check. `pip check` and dependency audits passed on both systems.
`python -m scripts.demo_focuslist` checked all 14 tools and the complete offline
playlist workflow without YouTube calls. Local-check stopped its server after use.
Corrected shell line endings after the first Linux setup attempt; the complete
Linux run then passed. The initial Linux environment lacked pytest-cov; installing
the same coverage plugin as CI resolved that setup error.

Published the verified files on `codex/submission-2-3` and opened
[PR #25](https://github.com/aangir14/YouTube_MCP_SE/pull/25). Commits use Harshil's
existing Git identity. Required teammate review applies before merging into main.
The duplicate SRS file with an incorrect PDF extension and the unused course
template remain local reference files and are excluded from the submission.
