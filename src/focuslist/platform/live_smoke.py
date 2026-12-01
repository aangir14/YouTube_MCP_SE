"""Run the fixed read-only YouTube smoke sequence from scheduled GitHub Actions."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from pathlib import Path
from tempfile import TemporaryDirectory

from focuslist.config import Settings
from focuslist.errors import ErrorCode, FocusListError, NoYouTubeChannelError
from focuslist.platform.auth import (
    GOOGLE_TOKEN_URI,
    READONLY_SCOPE,
    AuthManager,
    MemoryCredentialStore,
    StoredOAuthCredentials,
)
from focuslist.platform.gateway import ProviderGateway
from focuslist.platform.live_provider import LiveVideoProvider
from focuslist.platform.quota import METHOD_COSTS
from focuslist.platform.storage import FocusListStorage

UNIT_CAP = 500
SEARCH_CAP = 5
SMOKE_VIDEO = "aircAruvnKk"
SMOKE_QUERY = "3blue1brown neural networks"
SMOKE_ENDPOINTS = ("check_channel_eligibility", "get_video_details", "search_video_ids")
CREDENTIAL_SECRET = "FOCUSLIST_SMOKE_CREDENTIALS_JSON"


def run_read_sequence(gateway: ProviderGateway) -> dict[str, int]:
    """Reserve the full fixed plan before calling any YouTube endpoint."""
    units = sum(METHOD_COSTS[endpoint][0] for endpoint in SMOKE_ENDPOINTS)
    searches = sum(METHOD_COSTS[endpoint][1] for endpoint in SMOKE_ENDPOINTS)
    with gateway.operation_budget(units, searches, scheduled_live_mode=True):
        if not gateway.check_channel_eligibility("scheduled-smoke"):
            raise NoYouTubeChannelError()
        if not any(video.video_id == SMOKE_VIDEO for video in gateway.get_video_details([SMOKE_VIDEO])):
            raise FocusListError(ErrorCode.VIDEO_UNAVAILABLE)
        if not gateway.search_video_ids(SMOKE_QUERY, max_results=1):
            raise RuntimeError("SMOKE_SEARCH_EMPTY")
    status = gateway.quota_manager.get_status()
    return {
        "general_units": status.general_units_used,
        "searches": status.search_calls_used,
        "youtube_attempts": gateway.network_attempts,
        "writes": gateway.writes,
    }


def run_scheduled_smoke(env: Mapping[str, str]) -> tuple[int, dict[str, object]]:
    """Use only the dedicated readonly grant and emit sanitized outcomes."""
    if env.get("GITHUB_ACTIONS") != "true" or env.get("GITHUB_EVENT_NAME") != "schedule":
        return 1, {"status": "DENIED", "reason": "SCHEDULE_REQUIRED"}
    if env.get("FOCUSLIST_LIVE_SMOKE_ENABLED") != "true":
        return 0, {"status": "PENDING", "reason": "OWNER_ENABLEMENT_REQUIRED"}
    secret = env.get(CREDENTIAL_SECRET)
    if not secret:
        return 0, {"status": "PENDING", "reason": "APPROVED_TEST_GRANT_REQUIRED"}

    try:
        credentials = StoredOAuthCredentials.model_validate_json(secret)
        if (
            set(credentials.scopes) != {READONLY_SCOPE}
            or credentials.token_uri != GOOGLE_TOKEN_URI
            or not credentials.access_token
            or not credentials.refresh_token
            or not credentials.client_id
        ):
            raise ValueError
    except ValueError:
        return 1, {"status": "FAIL", "reason": "INVALID_READONLY_TEST_GRANT"}

    try:
        with TemporaryDirectory(prefix="focuslist-live-smoke-") as scratch:
            settings = Settings(
                _env_file=None,  # type: ignore[call-arg]
                provider="live",
                db_path=Path(scratch) / "quota.db",
                daily_general_quota=10_000,
                daily_search_quota=100,
                quota_safety_margin=0.05,
                request_unit_cap=UNIT_CAP,
                scheduled_live_mode=True,
                scheduled_live_unit_cap=UNIT_CAP,
                scheduled_live_search_cap=SEARCH_CAP,
                cache_enabled=False,
                max_retries=0,
                request_timeout_seconds=15,
            )
            storage = FocusListStorage(settings.db_path)
            auth = AuthManager(
                settings=settings, storage=storage, credential_store=MemoryCredentialStore(credentials)
            )
            from google_auth_httplib2 import AuthorizedHttp
            from httplib2 import Http

            google_credentials = auth.build_google_credentials()
            http = Http(timeout=settings.request_timeout_seconds)
            http.follow_redirects = False
            transport = AuthorizedHttp(
                google_credentials,
                http=http,
                max_refresh_attempts=0,
            )
            provider = LiveVideoProvider(
                settings, credentials=google_credentials, http_transport=transport
            )
            counts = run_read_sequence(ProviderGateway(provider, storage=storage, settings=settings))
    except FocusListError as exc:
        return 1, {"status": "FAIL", "reason": exc.code.value}
    except Exception:  # noqa: BLE001
        # Validation, SDK and transport exception text can carry confidential request data.
        return 1, {"status": "FAIL", "reason": "SMOKE_PROBE_FAILED"}
    return 0, {"status": "PASS", **counts}


def main() -> int:
    status, report = run_scheduled_smoke(os.environ)
    print(json.dumps(report, sort_keys=True))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
