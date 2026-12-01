"""C22 fixture-only regressions for the release, smoke, scoring, and quota gates."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from focuslist.config import Settings
from focuslist.context import RequestContext
from focuslist.discovery.scoring import (
    format_reason,
    mean_normalized_vector,
    most_frequent_primary_language,
    preflight_non_gateway,
    read_with_accounting,
    resolve_authorized_account,
)
from focuslist.errors import AuthRequiredError, InvalidArgumentsError, QuotaBudgetExceededError
from focuslist.platform import live_smoke
from focuslist.platform.auth import READONLY_SCOPE
from focuslist.platform.compliance import scan_repository_secrets
from focuslist.platform.fixture_provider import FixtureVideoProvider
from focuslist.platform.gateway import ProviderGateway
from focuslist.platform.quota import QuotaManager, estimate_operation_cost
from focuslist.platform.storage import FocusListStorage
from focuslist.types import VideoRecord


class SmokeFixture(FixtureVideoProvider):
    def __init__(self, settings: Settings, **_: object) -> None:
        super().__init__(settings.fixture_dir)
        self._videos = {
            live_smoke.SMOKE_VIDEO: VideoRecord(
                video_id=live_smoke.SMOKE_VIDEO,
                canonical_url=f"https://www.youtube.com/watch?v={live_smoke.SMOKE_VIDEO}",
                title="Public smoke seed (synthetic metadata)",
                channel_id="UC0000000000000000000000",
                channel_title="Synthetic channel",
            )
        }


def test_scheduled_smoke_requires_schedule_opt_in_and_readonly_grant(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("The provider must not initialize without an approved schedule and grant")

    monkeypatch.setattr(live_smoke, "LiveVideoProvider", unexpected)
    flags = {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "schedule"}
    enabled = {**flags, "FOCUSLIST_LIVE_SMOKE_ENABLED": "true"}
    assert live_smoke.run_scheduled_smoke({**enabled, "GITHUB_EVENT_NAME": "pull_request"}) == (
        1, {"status": "DENIED", "reason": "SCHEDULE_REQUIRED"},
    )
    assert live_smoke.run_scheduled_smoke(flags) == (
        0, {"status": "PENDING", "reason": "OWNER_ENABLEMENT_REQUIRED"},
    )
    assert live_smoke.run_scheduled_smoke(enabled) == (
        0, {"status": "PENDING", "reason": "APPROVED_TEST_GRANT_REQUIRED"},
    )
    for invalid in ("malformed grant", _grant(scopes=[READONLY_SCOPE, "write"]),
                    _grant(token_uri="https://example.invalid/token")):
        assert live_smoke.run_scheduled_smoke({**enabled, live_smoke.CREDENTIAL_SECRET: invalid}) == (
            1, {"status": "FAIL", "reason": "INVALID_READONLY_TEST_GRANT"},
        )


def _grant(**changes: object) -> str:
    stamp = datetime(2099, 1, 1, tzinfo=UTC).isoformat()
    return json.dumps({
        "access_token": "synthetic", "refresh_token": "synthetic-refresh",
        "client_id": "synthetic-client", "scopes": [READONLY_SCOPE],
        "expires_at": stamp, "refresh_token_issued_at": stamp, **changes,
    })


def test_scheduled_smoke_uses_fixed_read_plan_and_ignores_host_caps(monkeypatch, tmp_path):
    monkeypatch.setenv("FOCUSLIST_PROVIDER", "fixture")
    monkeypatch.setenv("FOCUSLIST_AUTH_STORE_DIR", str(tmp_path / "never"))
    monkeypatch.setenv("FOCUSLIST_SCHEDULED_LIVE_UNIT_CAP", "1")
    created = []

    def factory(settings: Settings, **kwargs: object) -> SmokeFixture:
        assert settings.provider == "live"
        assert (settings.scheduled_live_unit_cap, settings.scheduled_live_search_cap) == (500, 5)
        fixture = SmokeFixture(settings, **kwargs)
        created.append(fixture)
        return fixture

    monkeypatch.setattr(live_smoke, "LiveVideoProvider", factory)
    status, report = live_smoke.run_scheduled_smoke({
        "GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "schedule",
        "FOCUSLIST_LIVE_SMOKE_ENABLED": "true", live_smoke.CREDENTIAL_SECRET: _grant(),
    })
    assert (status, report) == (0, {
        "status": "PASS", "general_units": 2, "searches": 1, "youtube_attempts": 3, "writes": 0,
    })
    assert [entry["method"] for entry in created[0].call_log] == list(live_smoke.SMOKE_ENDPOINTS)
    assert not (tmp_path / "never").exists()


@pytest.mark.parametrize(("used_units", "used_searches"), [(499, 0), (0, 5)])
def test_scheduled_budget_denial_is_zero_reads_and_zero_writes(tmp_path, used_units, used_searches):
    cfg = Settings(provider="fixture", db_path=tmp_path / "quota.db", scheduled_live_mode=True)
    db = FocusListStorage(cfg.db_path)
    quota = QuotaManager(storage=db, settings=cfg)
    quota.charge_attempt(used_units, used_searches)
    provider = SmokeFixture(cfg)
    gateway = ProviderGateway(provider, storage=db, quota_manager=quota, settings=cfg)
    with pytest.raises(QuotaBudgetExceededError, match="Scheduled live CI"):
        live_smoke.run_read_sequence(gateway)
    assert provider.requests == provider.network_attempts == provider.writes == 0
    assert not quota.can_afford_retry(2, 1)


def test_quota_estimates_handle_invalid_cache_and_exhausted_budgets(tmp_path):
    cfg = Settings(provider="fixture", db_path=tmp_path / "quota.db")
    db = FocusListStorage(cfg.db_path)
    quota = QuotaManager(storage=db, settings=cfg)
    with pytest.raises(InvalidArgumentsError):
        quota.reserve(-1)
    with pytest.raises(InvalidArgumentsError):
        quota.charge_attempt(0, -1)
    for invalid in (True, 0, 51, "12"):
        with pytest.raises(InvalidArgumentsError, match="item_count"):
            estimate_operation_cost("confirm_playlist", {"item_count": invalid}, settings=cfg)
    assert not estimate_operation_cost(
        "confirm_playlist", {"item_count": 50}, settings=cfg.model_copy(update={"request_unit_cap": 500})
    ).feasible
    args = {"video_url_or_id": "syn_vid0001"}
    db.set_cache("video_detail", {"video_id": args["video_url_or_id"]}, "video", {"synthetic": True})
    cached = estimate_operation_cost("get_video_details", args, quota_manager=quota, storage=db)
    assert cached.cache_hits == 1 and cached.estimated_general_units == 0
    bad = estimate_operation_cost(
        "get_video_details", {"video_url_or_id": "invalid"}, quota_manager=quota, storage=db
    )
    assert bad.cache_hits == 0 and bad.estimated_general_units == 1
    quota.mark_exhausted("search")
    assert not quota.can_afford_retry(0, 1)
    assert not estimate_operation_cost("propose_playlist", quota_manager=quota).feasible
    quota.mark_exhausted("general")
    assert not quota.can_afford_retry(1)
    assert not estimate_operation_cost("audit_playlist", quota_manager=quota).feasible
    cfg.scheduled_live_mode = True
    assert not estimate_operation_cost("confirm_playlist", {"item_count": 12}, settings=cfg).feasible


def test_shared_scoring_context_accounts_for_direct_provider_and_denies_before_dispatch():
    cfg = Settings(provider="fixture", daily_general_quota=8, daily_search_quota=2,
                   quota_safety_margin=0)
    context = RequestContext(settings=cfg)
    provider = FixtureVideoProvider()
    assert resolve_authorized_account(context) == "fixture_learner"
    assert resolve_authorized_account(
        context, SimpleNamespace(get_status=lambda: SimpleNamespace(
            authenticated=True, account_id="synthetic-learner"
        ))
    ) == "synthetic-learner"
    with pytest.raises(AuthRequiredError):
        resolve_authorized_account(context, SimpleNamespace(get_status=lambda: SimpleNamespace(
            authenticated=False, account_id=None
        )))
    with pytest.raises(AuthRequiredError):
        resolve_authorized_account(RequestContext(settings=cfg.model_copy(update={"provider": "live"})))
    preflight_non_gateway(context, provider, 1, 1)
    assert read_with_accounting(context, provider, lambda: provider.get_video_details(["syn_vid0001"]))
    assert read_with_accounting(
        context, provider, lambda: provider.search_video_ids("recursion", max_results=1), search=True
    )
    assert (context.quota_used, context.search_calls_used) == (1, 1)
    with pytest.raises(QuotaBudgetExceededError):
        preflight_non_gateway(context, provider, 1, 2)
    assert provider.network_attempts == 2 and provider.writes == 0
    assert mean_normalized_vector([{}, {"python": 1}]) == {"python": 1.0}
    assert most_frequent_primary_language([None, "und", "!!"]) is None
    assert format_reason({}, empty_msg="long empty reason", max_length=10) == "long em..."


def test_fixture_privacy_scan_redacts_values_and_detects_raw_artifacts(tmp_path: Path):
    fixtures = tmp_path / "tests" / "fixtures"
    (fixtures / "raw").mkdir(parents=True)
    (fixtures / "raw" / "recording.bin").write_bytes(b"synthetic bytes")
    (fixtures / "public.json").write_text('{"email":"sample@example.invalid"}', encoding="utf-8")
    (fixtures / "bad.json").write_text('{"phoneNumber":"0000000000"}', encoding="utf-8")
    assert sorted(scan_repository_secrets(tmp_path)) == [
        "tests/fixtures/bad.json:1: personal contact field",
        "tests/fixtures/raw/recording.bin: private local configuration or recording",
    ]
