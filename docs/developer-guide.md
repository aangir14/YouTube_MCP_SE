# Developer, provider and fixture guide

## Offline development

Use the editable installation in the [quick start](../README.md#quick-start-and-setup). The checkout contains the fixture data, skill instructions and docs used by the course demo.

```bash
python -m pip install --upgrade pip 'setuptools>=84.1.0' wheel
python -m pip install --no-build-isolation -e '.[dev]' 'pytest-cov>=7' mypy build pip-audit
export FOCUSLIST_PROVIDER=fixture
focuslist doctor --local-check
python -m focuslist.platform.compliance --write-reference
python -m focuslist.platform.compliance
bash scripts/fixture-release-checks.sh "$(mktemp -d)"
```

Run the release script on Linux. The PR workflow compiles/verifies packages, checks installed dependencies and audits public advisory data during setup. It then runs commands using a clean environment and an isolated network namespace with loopback for mocked OAuth and stdio tests. Pass the script a report directory outside the checkout. Coverage JSON and benchmark results are saved even when a release threshold fails. The six-skill inventory, vault links and server-generated reference are enforced alongside Ruff, mypy, the fixture suite, Google import boundaries and secret and personal-contact canaries.

## Provider, fixtures and recording

Feature code uses `VideoProvider` domain records and routes operations through `ProviderGateway` to preserve quota and cache accounting. Google SDK imports belong under `src/focuslist/platform`. `FixtureVideoProvider` replays deterministic synthetic JSON, `FaultInjectionProvider` simulates documented failures, and `LiveVideoProvider` calls official YouTube Data API endpoints. Tests with a Google service mock exercise the live mapping without network calls. [Provider mapping and recording contract](adr/ADR-005-official-youtube-provider-mapping.md)

Use synthetic IDs, timestamps and observations for new tests. Develop fixtures under a separate scratch directory, review the JSON, then add only the synthetic data or approved public metadata. Send diagnostics to stderr when using MCP stdio.

```bash
focuslist record-fixtures --help
focuslist record-fixtures --output /tmp/focuslist-synthetic-export --query recursion --max-videos 5
```

The export accepts 1–15 videos and writes the allowlisted public video, channel and category fields into a new directory outside the working folder. Default fixture mode works even when the host is set to live. The explicit `--live` flag requires an authorised test grant and preflights up to N+2 general units and one search. Run it only for an approved recording and review the resulting metadata before any submission. Keep raw recordings, private account data and credentials outside the checkout.

## Scheduled smoke and reauthorisation

The dedicated workflow runs Tuesdays at 06:23 UTC from the default branch. It is schedule-only, uses read-only repository permissions, and runs only when its owner-controlled opt-in is enabled. Before enabling, restrict the `youtube-live-smoke` GitHub environment to the reviewed default branch and configure any required reviewers. Provision only a dedicated read-only test grant in the environment-scoped `FOCUSLIST_SMOKE_CREDENTIALS_JSON` secret. The secret uses the application's local OAuth credential bundle format. Keep the raw bundle outside the repository, issue tracker, logs and artifacts. Enable through the repository variable `FOCUSLIST_LIVE_SMOKE_ENABLED=true` after approval. [GitHub scheduling and default-branch behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

The job reserves two general units and one search before checking channel eligibility, fetching one public video and running one one-result search. It uses no playlist writes. The application hard caps are 500 general units and five searches, with retries disabled and the grant held in process memory. Its summary exposes only a status and reason or counters. Current Google documentation lists default limits of 10,000 general units and 100 searches per day, reset at Pacific midnight. Confirm the actual approved project's quotas in Google Cloud Console before enabling smoke. [YouTube quota calculator](https://developers.google.com/youtube/data/determine_quota_cost)

To replace an expired or revoked Testing-mode grant, set `FOCUSLIST_PROVIDER=live`, `FOCUSLIST_OAUTH_CLIENT_FILE`, `FOCUSLIST_AUTH_STORE_DIR` and `FOCUSLIST_DB_PATH` in the operator's terminal. Use an external client file and a dedicated user-only auth folder and database. Run `focuslist auth login`, review the read-only scope, complete Google consent as the designated test user, and verify the scope with `focuslist auth status`. Transfer the new local credential bundle through the approved secret-management process. External apps in Testing use seven-day refresh-token expiry for YouTube scopes. An authentication failure stops the live check and reports its reason. [Google OAuth audience and Testing mode](https://support.google.com/cloud/answer/15549945?hl=en)

The fixture result does not verify actual Cloud settings or real-account renewal.
Live playlist changes use the [same reviewed workflow](user-guide.md#create-or-recover-a-playlist).

## Input formats

Shared helpers in `focuslist.metadata` validate inputs before provider calls.
Video inputs accept an 11-character ID or supported watch, short, Shorts or embed
URL. Channels accept a channel ID, handle or supported URL. Playlist parsing
accepts a supported playlist reference and checks it separately from availability.

`parse_duration_seconds` turns whole-second ISO-8601 durations such as `PT2H`
into seconds. Date parsing produces UTC timestamps; language matching compares
the primary language, so `en-GB` and `en-US` match. Missing values remain unknown.

```python
from focuslist.metadata import parse_video_id, parse_duration_seconds
video_id = parse_video_id("https://youtu.be/syn_vid0001")
seconds = parse_duration_seconds("PT2H", allow_zero=False)
```

[Input tests](../tests/unit/test_metadata.py) ·
[Provider-boundary tests](../tests/integration/test_metadata_boundary.py)
