"""Offline integration tests for LiveVideoProvider using mocked Google API service (C13)."""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import Mock

import pytest
from googleapiclient.errors import HttpError

from focuslist.config import Settings
from focuslist.context import RequestContext
from focuslist.discovery.channels import ChannelDiscovery
from focuslist.discovery.recommendations import RecommendationService
from focuslist.discovery.videos import VideoDiscovery
from focuslist.errors import (
    AuthExpiredError,
    AuthRequiredError,
    ChannelUnavailableError,
    ErrorCode,
    FocusListError,
    NetworkTimeoutError,
    QuotaBudgetExceededError,
    QuotaExhaustedError,
    RateLimitedError,
    UpstreamFailureError,
    UpstreamUnavailableError,
    VideoUnavailableError,
)
from focuslist.platform.gateway import ProviderGateway
from focuslist.platform.live_provider import LiveVideoProvider
from focuslist.platform.storage import FocusListStorage


class _FakeResp:
    def __init__(self, status: int, reason: str = "") -> None:
        self.status = status
        self.reason = reason


class _FakeRequest:
    def __init__(self, payload: Any = None, exc: Exception | None = None) -> None:
        self._payload = payload
        self._exc = exc

    def execute(self) -> Any:
        if self._exc is not None:
            raise self._exc
        return self._payload


class _FakeEndpoint:
    def __init__(self, handler: Any) -> None:
        self._handler = handler

    def list(self, **kwargs: Any) -> _FakeRequest:
        return self._handler(**kwargs)


class _FakeYouTubeService:
    def __init__(self, channel_id: str = "UC_ch_001") -> None:
        self.channel_id = channel_id
        self.video_calls: list[dict[str, Any]] = []
        self.search_calls: list[dict[str, Any]] = []
        self.channel_calls: list[dict[str, Any]] = []
        self.playlist_item_calls: list[dict[str, Any]] = []
        self.subscription_calls: list[dict[str, Any]] = []
        self.playlist_calls: list[dict[str, Any]] = []
        self.category_calls: list[dict[str, Any]] = []
        self.forced_exc: Exception | None = None
        self.raw_override: Any = None

    def videos(self) -> _FakeEndpoint:
        def _handle(**kwargs: Any) -> _FakeRequest:
            self.video_calls.append(kwargs)
            if self.forced_exc is not None:
                return _FakeRequest(exc=self.forced_exc)
            if self.raw_override is not None:
                return _FakeRequest(payload=self.raw_override)
            if kwargs.get("myRating") == "like":
                return _FakeRequest(
                    payload={
                        "items": [
                            {"id": "like_vid_001", "snippet": {"channelId": "UC_ch_001"}},
                        ],
                        "nextPageToken": None,
                    }
                )
            ids = [i for i in str(kwargs.get("id", "")).split(",") if i]
            items = []
            for vid in ids:
                if vid == "priv_vid_00":
                    items.append({"id": vid, "status": {"privacyStatus": "private"}})
                    continue
                items.append(
                    {
                        "id": vid,
                        "snippet": {
                            "title": f"Title \u200b{vid}",
                            "channelId": self.channel_id,
                            "channelTitle": "Test Channel",
                            "description": "Structured lecture.",
                            "publishedAt": "2026-05-01T10:00:00Z",
                            "tags": ["python", "cs"],
                            "categoryId": "27",
                            "defaultAudioLanguage": "en-US",
                            "liveBroadcastContent": "none",
                        },
                        "contentDetails": {
                            "duration": "PT10M",
                            "caption": "true",
                            "contentRating": {},
                        },
                        "status": {"privacyStatus": "public"},
                        "statistics": {"viewCount": "100", "likeCount": "10"},
                    }
                )
            return _FakeRequest(payload={"items": items})

        return _FakeEndpoint(_handle)

    def search(self) -> _FakeEndpoint:
        def _handle(**kwargs: Any) -> _FakeRequest:
            self.search_calls.append(kwargs)
            if self.forced_exc is not None:
                return _FakeRequest(exc=self.forced_exc)
            page_idx = len(self.search_calls)
            max_res = int(kwargs.get("maxResults", 50))
            items = [
                {"id": {"videoId": f"srch_{page_idx}_{i:04d}"}} for i in range(max_res)
            ]
            # Always emit nextPageToken to prove page/item cap stops pagination
            return _FakeRequest(payload={"items": items, "nextPageToken": f"tok_{page_idx}"})

        return _FakeEndpoint(_handle)

    def channels(self) -> _FakeEndpoint:
        def _handle(**kwargs: Any) -> _FakeRequest:
            self.channel_calls.append(kwargs)
            if self.forced_exc is not None:
                return _FakeRequest(exc=self.forced_exc)
            return _FakeRequest(
                payload={
                    "items": [
                        {
                            "id": self.channel_id,
                            "snippet": {
                                "title": "Test Channel",
                                "customUrl": "@testchan",
                                "description": "Educational CS.",
                                "defaultLanguage": "en",
                            },
                            "statistics": {
                                "subscriberCount": "999",
                                "hiddenSubscriberCount": True,
                                "videoCount": "42",
                            },
                            "topicDetails": {"topicCategories": ["https://en.wikipedia.org/wiki/CS"]},
                            "contentDetails": {"relatedPlaylists": {"uploads": "UU_ch_001"}},
                        }
                    ]
                }
            )

        return _FakeEndpoint(_handle)

    def playlistItems(self) -> _FakeEndpoint:
        def _handle(**kwargs: Any) -> _FakeRequest:
            self.playlist_item_calls.append(kwargs)
            return _FakeRequest(
                payload={"items": [{"contentDetails": {"videoId": "upl_vid_001"}}]}
            )

        return _FakeEndpoint(_handle)

    def subscriptions(self) -> _FakeEndpoint:
        def _handle(**kwargs: Any) -> _FakeRequest:
            self.subscription_calls.append(kwargs)
            return _FakeRequest(
                payload={
                    "items": [
                        {
                            "snippet": {
                                "resourceId": {"channelId": "UC_sub_001"},
                                "publishedAt": "2026-04-01T00:00:00Z",
                            }
                        }
                    ]
                }
            )

        return _FakeEndpoint(_handle)

    def playlists(self) -> _FakeEndpoint:
        def _handle(**kwargs: Any) -> _FakeRequest:
            self.playlist_calls.append(kwargs)
            return _FakeRequest(
                payload={
                    "items": [
                        {
                            "id": "PL_own_001",
                            "snippet": {"title": "My List"},
                            "contentDetails": {"itemCount": 3},
                            "status": {"privacyStatus": "private"},
                        }
                    ]
                }
            )

        return _FakeEndpoint(_handle)

    def videoCategories(self) -> _FakeEndpoint:
        def _handle(**kwargs: Any) -> _FakeRequest:
            self.category_calls.append(kwargs)
            return _FakeRequest(
                payload={"items": [{"id": "27", "snippet": {"title": "Education"}}]}
            )

        return _FakeEndpoint(_handle)


def _http_error(status: int, reason: str = "") -> HttpError:
    body = json.dumps(
        {"error": {"code": status, "errors": [{"reason": reason}], "message": "raw secret body"}}
    ).encode("utf-8")
    return HttpError(_FakeResp(status, reason), body)


def test_live_provider_requires_auth_when_no_credentials() -> None:
    provider = LiveVideoProvider()
    with pytest.raises(AuthRequiredError):
        provider.get_video_details(["vid_1234567"])


def test_live_provider_batching_sanitization_and_private_filtering() -> None:
    svc = _FakeYouTubeService()
    observed: list[tuple[str, int]] = []
    provider = LiveVideoProvider(
        service=svc,
        attempt_observer=lambda ep, n: observed.append((ep, n)),
    )

    ids = [f"vid_{i:07d}" for i in range(60)] + ["priv_vid_00", "vid_0000000"]
    videos = provider.get_video_details(ids)

    # 61 unique IDs -> 2 batched videos.list calls (50 + 11), private item dropped
    assert len(svc.video_calls) == 2
    assert len(videos) == 60
    assert videos[0].duration_seconds == 600
    assert videos[0].language == "en-us"
    assert videos[0].untrusted is True
    assert "\u200b" not in videos[0].title
    assert provider.network_attempts == 2
    assert observed == [("videos.list", 1), ("videos.list", 1)]


def test_live_provider_search_caps_pages_even_with_next_page_token() -> None:
    svc = _FakeYouTubeService()
    provider = LiveVideoProvider(service=svc)

    results = provider.search_candidates("recursion", max_results=75)
    # 75 items -> 2 search pages (50 + 25), then 2 batched detail calls (50 + 25)
    assert len(svc.search_calls) == 2
    assert len(svc.video_calls) == 2
    assert len(results) == 75
    assert provider.network_attempts == 4


def test_fr1_uses_two_search_pages_and_six_general_units_on_mock_transport() -> None:
    service = _FakeYouTubeService(channel_id="UC" + "a" * 22)
    provider = LiveVideoProvider(service=service)
    discovery = VideoDiscovery(provider, RequestContext(settings=Settings(provider="live")))

    response = discovery.tool_response(lambda: discovery.similar("seed_vid001", limit=50))

    assert response["result"]["candidate_count"] == 101
    assert response["result"]["eligible_count"] == 101
    assert response["result"]["count"] == 50
    assert response["meta"]["quota_used"] == 6
    assert response["meta"]["search_calls"] == 2
    assert [call["maxResults"] for call in service.search_calls] == [50, 50]
    assert all("pageToken" not in call for call in service.search_calls)
    assert len(service.channel_calls) == len(service.playlist_item_calls) == 1
    assert [len(call["id"].split(",")) for call in service.video_calls] == [1, 50, 50, 1]
    assert provider.network_attempts == 8


def test_live_provider_channel_account_and_categories_parity() -> None:
    svc = _FakeYouTubeService()
    provider = LiveVideoProvider(service=svc)

    ch = provider.get_channel_details(handle="@testchan")
    assert ch is not None
    assert ch.channel_id == "UC_ch_001"
    assert ch.subscriber_count is None  # hiddenSubscriberCount=True respected

    uploads = provider.get_channel_recent_uploads("UC_ch_001", max_results=10)
    assert len(uploads) == 1 and uploads[0].video_id == "upl_vid_001"

    likes = provider.get_user_likes("acc_1", max_results=10)
    assert len(likes) == 1 and likes[0].timestamp_provenance == "unknown"

    subs = provider.get_user_subscriptions("acc_1", max_results=10)
    assert len(subs) == 1 and subs[0].timestamp_provenance == "genuine"

    playlists = provider.get_user_playlists("acc_1", max_results=10)
    assert playlists[0]["playlist_id"] == "PL_own_001"

    cats = provider.get_categories("US")
    assert cats == [{"id": "27", "title": "Education"}]

    assert provider.check_channel_eligibility("acc_1") is True


@pytest.mark.parametrize(
    ("exc", "expected_cls", "is_channel"),
    [
        (_http_error(401, "authError"), AuthExpiredError, False),
        (_http_error(403, "quotaExceeded"), QuotaExhaustedError, False),
        (_http_error(403, "rateLimitExceeded"), RateLimitedError, False),
        (_http_error(403, "forbidden"), AuthRequiredError, False),
        (_http_error(404, "notFound"), VideoUnavailableError, False),
        (_http_error(404, "notFound"), ChannelUnavailableError, True),
        (_http_error(429, "tooManyRequests"), RateLimitedError, False),
        (_http_error(500, "backendError"), UpstreamFailureError, False),
        (_http_error(503, "serviceUnavailable"), UpstreamUnavailableError, False),
        (TimeoutError("timed out"), NetworkTimeoutError, False),
    ],
)
def test_live_provider_safe_error_mapping_without_raw_bodies(
    exc: Exception,
    expected_cls: type[Exception],
    is_channel: bool,
) -> None:
    svc = _FakeYouTubeService()
    svc.forced_exc = exc
    provider = LiveVideoProvider(service=svc)

    with pytest.raises(expected_cls) as exc_info:
        if is_channel:
            provider.get_channel_details(channel_id="UC_ch_001")
        else:
            provider.get_video_details(["vid_1234567"])

    assert "raw secret body" not in str(exc_info.value)


def test_live_provider_rejects_malformed_response_payload() -> None:
    svc = _FakeYouTubeService()
    svc.raw_override = ["not", "a", "dict"]
    provider = LiveVideoProvider(service=svc)

    with pytest.raises(UpstreamFailureError):
        provider.get_video_details(["vid_1234567"])


def test_playlist_page_preserves_placeholders_and_next_page_signal() -> None:
    service = Mock()
    pid = "PL_c19_mock_playlist"
    playlist = service.playlists.return_value.list
    playlist.return_value.execute.return_value = {
        "items": [{"id": pid, "contentDetails": {"itemCount": 51}}],
    }
    pages = service.playlistItems.return_value.list
    pages.return_value.execute.return_value = {
        "items": [
            {"snippet": {"title": "Deleted video"}},
            {"snippet": {"title": "Private video", "resourceId": {"videoId": "vid_1234567"}}},
            {"contentDetails": {"videoId": "vid_2345678"}},
        ],
        "nextPageToken": "opaque-synthetic-page",
    }
    provider = LiveVideoProvider(service=service)
    assert provider.get_playlist_info(pid).item_count == 51
    page = provider.get_playlist_page(pid, "start-synthetic", page_size=50)
    assert [(row.video_id, row.availability_hint) for row in page.entries] == [
        (None, "deleted"), ("vid_1234567", "private"), ("vid_2345678", None),
    ]
    assert page.next_page_token == "opaque-synthetic-page"
    playlist.assert_called_once_with(part="contentDetails", id=pid)
    pages.assert_called_once_with(
        part="snippet,contentDetails", playlistId=pid,
        maxResults=50, pageToken="start-synthetic",
    )
    assert provider.network_attempts == 2 and provider.writes == 0


def test_playlist_availability_keeps_quota_and_access_failures_distinct() -> None:
    service = Mock()
    provider = LiveVideoProvider(service=service)
    pid = "PL_c19_inaccessible"
    service.playlists.return_value.list.return_value.execute.return_value = {"items": []}
    with pytest.raises(FocusListError) as absent:
        provider.get_playlist_info(pid)
    assert absent.value.code == ErrorCode.PLAYLIST_UNAVAILABLE
    request = service.playlistItems.return_value.list.return_value
    request.execute.side_effect = _http_error(403, "playlistItemsNotAccessible")
    with pytest.raises(FocusListError) as inaccessible:
        provider.get_playlist_page(pid)
    assert inaccessible.value.code == ErrorCode.PLAYLIST_UNAVAILABLE
    request.execute.side_effect = _http_error(403, "quotaExceeded")
    with pytest.raises(QuotaExhaustedError):
        provider.get_playlist_page(pid)
    assert provider.network_attempts == 3 and provider.writes == 0


class _FullDiscoveryService(_FakeYouTubeService):
    @staticmethod
    def channel_id_at(index: int) -> str:
        return f"UC{index:022d}"

    def __init__(self) -> None:
        super().__init__(self.channel_id_at(0))

    def channels(self) -> _FakeEndpoint:
        def handle(**kwargs: Any) -> _FakeRequest:
            self.channel_calls.append(kwargs)
            records = [
                {
                    "id": cid,
                    "snippet": {"title": "Recursion workshop", "description": "Graph study",
                                "defaultLanguage": "en"},
                    "statistics": {"videoCount": "50"},
                    "contentDetails": {"relatedPlaylists": {"uploads": "UU" + cid[2:]}},
                }
                for cid in kwargs["id"].split(",")
            ]
            return _FakeRequest(payload={"items": records})

        return _FakeEndpoint(handle)

    def search(self) -> _FakeEndpoint:
        def handle(**kwargs: Any) -> _FakeRequest:
            self.search_calls.append(kwargs)
            start = (len(self.search_calls) - 1) * 50
            ids = (
                [{"channelId": self.channel_id_at(n)} for n in range(start + 1, start + 51)]
                if kwargs["type"] == "channel"
                else [{"videoId": f"new{n:08d}"} for n in range(start, start + 50)]
            )
            return _FakeRequest(payload={"items": [{"id": identity} for identity in ids]})

        return _FakeEndpoint(handle)

    def videos(self) -> _FakeEndpoint:
        regular = super().videos()

        def handle(**kwargs: Any) -> _FakeRequest:
            if "myRating" not in kwargs:
                return regular.list(**kwargs)
            self.video_calls.append(kwargs)
            page = int(kwargs.get("pageToken", 0))
            return _FakeRequest(payload={
                "items": [{"id": f"lik{n:08d}", "snippet": {"channelId": self.channel_id}}
                          for n in range(page * 50, (page + 1) * 50)],
                "nextPageToken": str(page + 1),
            })

        return _FakeEndpoint(handle)

    def subscriptions(self) -> _FakeEndpoint:
        def handle(**kwargs: Any) -> _FakeRequest:
            self.subscription_calls.append(kwargs)
            page = int(kwargs.get("pageToken", 0))
            return _FakeRequest(payload={
                "items": [{"snippet": {"resourceId": {"channelId": self.channel_id_at(n)}}}
                          for n in range(page * 50, (page + 1) * 50)],
                "nextPageToken": str(page + 1),
            })

        return _FakeEndpoint(handle)

    def playlists(self) -> _FakeEndpoint:
        def handle(**kwargs: Any) -> _FakeRequest:
            self.playlist_calls.append(kwargs)
            return _FakeRequest(payload={"items": [{"id": f"PL{n:024d}"} for n in range(5)]})

        return _FakeEndpoint(handle)

    def playlistItems(self) -> _FakeEndpoint:
        def handle(**kwargs: Any) -> _FakeRequest:
            self.playlist_item_calls.append(kwargs)
            playlist = kwargs["playlistId"]
            index = int(playlist[2:])
            page = int(kwargs.get("pageToken", 0))
            prefix = "upl" if playlist.startswith("UU") else "ent"
            return _FakeRequest(payload={
                "items": [
                    {"contentDetails": {"videoId": f"{prefix}{index * 100 + page * 50 + n:08d}"}}
                    for n in range(kwargs["maxResults"])
                ],
                "nextPageToken": str(page + 1),
            })

        return _FakeEndpoint(handle)


def _full_discovery(tmp_path):
    cfg = Settings(provider="live", db_path=tmp_path / "quota.db", cache_enabled=False, max_retries=0)
    service = _FullDiscoveryService()
    raw = LiveVideoProvider(cfg, service=service)
    gateway = ProviderGateway(raw, storage=FocusListStorage(cfg.db_path), settings=cfg)
    return service, raw, gateway, RequestContext(settings=cfg, account_id="synthetic-learner")


def test_fr2_full_rerank_batches_upload_lookup_and_stays_within_quota(tmp_path) -> None:
    service, raw, gateway, context = _full_discovery(tmp_path)
    channels = ChannelDiscovery(gateway, context)
    response = channels.tool_response(lambda: channels.similar(service.channel_id))
    result, meta = response["result"], response["meta"]
    assert (result["candidate_count"], result["reranked_count"], result["count"]) == (100, 10, 10)
    assert meta["quota_used"] <= 25 and meta["search_calls"] <= 3
    assert raw.network_attempts == meta["quota_used"] + meta["search_calls"] and raw.writes == 0
    lookups = [call for call in service.channel_calls if call["part"] == "contentDetails"]
    assert [len(call["id"].split(",")) for call in lookups] == [1, 10]


def test_fr3_all_sources_at_full_limits_stay_within_quota(tmp_path) -> None:
    service, raw, gateway, context = _full_discovery(tmp_path)
    recommendations = RecommendationService(gateway, context)
    response = recommendations.tool_response(
        lambda: recommendations.recommend(["likes", "subscriptions", "playlists"], topic="graph"),
    )
    result, meta = response["result"], response["meta"]
    assert result["source_counts"] == {"likes": 200, "subscriptions": 200, "playlist_items": 500}
    assert result["count"] > 0 and any("quota limit reduced" in text for text in result["warnings"])
    assert meta["quota_used"] <= 40 and meta["search_calls"] <= 3
    assert raw.network_attempts == meta["quota_used"] + meta["search_calls"] and raw.writes == 0
    assert len(service.playlist_item_calls) == 10


def test_live_composite_call_rejects_an_insufficient_reservation_before_dispatch(tmp_path) -> None:
    service, raw, gateway, _ = _full_discovery(tmp_path)
    with gateway.operation_budget(1), pytest.raises(QuotaBudgetExceededError):
        gateway.get_channel_upload_ids(service.channel_id)
    assert raw.network_attempts == raw.writes == 0
    assert not service.channel_calls and not service.playlist_item_calls
