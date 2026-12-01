"""Live official YouTube Data API v3 provider implementation (SRS FR-11.1–FR-11.3, C13)."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from collections.abc import Callable
from datetime import datetime
from typing import Any, Literal

from focuslist.config import Settings, get_settings
from focuslist.errors import (
    AuthExpiredError,
    AuthRequiredError,
    ChannelUnavailableError,
    ErrorCode,
    FocusListError,
    InvalidArgumentsError,
    NetworkTimeoutError,
    NoYouTubeChannelError,
    QuotaExhaustedError,
    RateLimitedError,
    UpstreamFailureError,
    UpstreamUnavailableError,
    VideoUnavailableError,
)
from focuslist.metadata import (
    format_duration_iso,
    normalise_activity_record,
    normalise_channel_record,
    normalise_video_record,
    parse_duration_seconds,
    parse_utc_datetime,
    select_video_language,
)
from focuslist.platform.auth import VALID_WRITE_SCOPES
from focuslist.platform.provider import VideoProvider
from focuslist.platform.write_contracts import (
    AmbiguousWriteError,
    WriteAuthorizationContext,
)
from focuslist.types import (
    AccountActivityRecord,
    ChannelRecord,
    PlaylistEntry,
    PlaylistInfo,
    PlaylistPage,
    VideoRecord,
    sanitize_untrusted_text,
)

_MAX_BATCH_SIZE = 50
_DEFAULT_PAGE_CAP = 5


def _safe_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        num = int(value)
        return num if num >= 0 else None
    except (TypeError, ValueError):
        return None


def _parse_optional_utc(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return parse_utc_datetime(value)
    except FocusListError:
        return None


def _extract_http_error_info(exc: Any) -> tuple[int | None, str]:
    """Extract status code and error reason safely without exposing raw response bodies."""
    status = getattr(getattr(exc, "resp", None), "status", None)
    reason = ""
    content = getattr(exc, "content", None)
    if isinstance(content, (bytes, bytearray)):
        try:
            payload = json.loads(content.decode("utf-8", errors="ignore"))
            errors = payload.get("error", {}).get("errors", [])
            if errors and isinstance(errors, list) and isinstance(errors[0], dict):
                reason = str(errors[0].get("reason", ""))
        except (ValueError, TypeError, AttributeError):
            reason = ""
    return status, reason


class LiveVideoProvider(VideoProvider):
    """Official YouTube Data API v3 read-only adapter (C13).

    Confines all Google client library imports strictly to this module.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        *,
        credentials: Any | None = None,
        credential_provider: Callable[[], Any] | None = None,
        auth_manager: Any | None = None,
        http_transport: Any | None = None,
        service: Any | None = None,
        attempt_observer: Callable[[str, int], None] | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self._credentials = credentials
        self._credential_provider = credential_provider
        self._auth_manager = auth_manager
        self._http_transport = http_transport
        self._service = service
        self._injected_service = service is not None
        self._attempt_observer = attempt_observer

        self.call_counts: dict[str, int] = defaultdict(int)
        self.requests: int = 0
        self.network_attempts: int = 0
        self.writes: int = 0

        # Confined imports: verified at initialization
        try:
            import google.auth  # noqa: F401
            import googleapiclient.discovery
            import googleapiclient.errors  # noqa: F401
        except ImportError as e:
            raise RuntimeError(
                f"Google API client libraries are required for LiveVideoProvider: {e}"
            ) from e

    def _build_verified_http(self, credentials: Any) -> Any:
        """Construct an authorized HTTPS transport with verified TLS and shared timeout."""
        if self._http_transport is not None:
            return self._http_transport
        import google_auth_httplib2
        import httplib2

        base_http = httplib2.Http(
            timeout=self.settings.request_timeout_seconds,
            disable_ssl_certificate_validation=False,
        )
        # AuthManager refreshes before dispatch. A silent 401 retry would bypass quota tracking.
        base_http.follow_redirects = False
        return google_auth_httplib2.AuthorizedHttp(
            credentials, http=base_http, max_refresh_attempts=0,
        )

    def _ensure_service(
        self, *, require_write: bool = False,
        write_context: WriteAuthorizationContext | None = None,
    ) -> Any:
        """Resolve injected credentials/service, verify scopes, or raise AuthRequiredError."""
        if self._auth_manager is not None and not self._injected_service:
            stored = self._auth_manager.ensure_valid_session(require_write=require_write)
            if write_context is not None and (
                write_context.credential_fingerprint
                != hashlib.sha256(stored.access_token.encode()).digest()
            ):
                raise AuthRequiredError("The approved YouTube session changed before dispatch.")
            if self._credentials is None or stored.access_token != self._credentials.token:
                self._service = None
                self._credentials = self._auth_manager.google_credentials_for(stored)
        elif require_write and self._auth_manager is not None:
            self._auth_manager.ensure_valid_session(require_write=True)

        if self._service is not None:
            if require_write and self._credentials is not None:
                scopes = getattr(self._credentials, "scopes", None)
                if scopes is not None and not any(s in VALID_WRITE_SCOPES for s in scopes):
                    raise AuthRequiredError(
                        "Playlist write operations require an approved YouTube write scope."
                    )
            return self._service

        if self._credentials is None and self._auth_manager is not None:
            self._credentials = self._auth_manager.build_google_credentials(
                require_write=require_write
            )
        elif self._credentials is None and self._credential_provider is not None:
            self._credentials = self._credential_provider()

        if self._credentials is None:
            raise AuthRequiredError(
                "Live YouTube operations require an authorized Google account. "
                "Run 'focuslist auth login' to authenticate, or switch to fixture mode."
            )
        if require_write:
            scopes = getattr(self._credentials, "scopes", None)
            if scopes is not None and not any(s in VALID_WRITE_SCOPES for s in scopes):
                raise AuthRequiredError(
                    "Playlist write operations require an approved YouTube write scope."
                )

        import googleapiclient.discovery

        http = self._build_verified_http(self._credentials)
        self._service = googleapiclient.discovery.build(
            "youtube", "v3", http=http, cache_discovery=False
        )
        return self._service

    def _execute_request(
        self,
        endpoint_name: str,
        request_obj: Any,
        *,
        is_channel: bool = False,
        is_playlist: bool = False,
    ) -> dict[str, Any]:
        """Execute a single Google API request, recording attempt and mapping errors safely."""
        from googleapiclient.errors import HttpError

        if self._attempt_observer is not None:
            self._attempt_observer(endpoint_name, 1)
        self.network_attempts += 1

        try:
            response = request_obj.execute()
        except TimeoutError as exc:
            raise NetworkTimeoutError(
                f"YouTube API request to '{endpoint_name}' timed out."
            ) from exc
        except HttpError as exc:
            status, reason = _extract_http_error_info(exc)
            if is_playlist and (
                status == 404 or (status == 403 and reason == "playlistItemsNotAccessible")
            ):
                raise FocusListError(ErrorCode.PLAYLIST_UNAVAILABLE) from exc
            if status == 401:
                raise AuthExpiredError(
                    "OAuth access token was rejected (HTTP 401). Re-authenticate."
                ) from exc
            if status == 403:
                if reason in {"quotaExceeded", "dailyLimitExceeded"}:
                    raise QuotaExhaustedError(
                        "YouTube Data API daily quota exhausted (HTTP 403)."
                    ) from exc
                if reason in {"rateLimitExceeded", "userRateLimitExceeded"}:
                    raise RateLimitedError(
                        "YouTube Data API rate limit exceeded (HTTP 403)."
                    ) from exc
                if reason in {"youtubeSignupRequired", "channelNotFound"}:
                    raise NoYouTubeChannelError(
                        "The authenticated Google account does not have an active YouTube channel."
                    ) from exc
                raise AuthRequiredError(
                    "YouTube Data API access forbidden for current credentials (HTTP 403)."
                ) from exc
            if status in {400, 404} and reason in {"youtubeSignupRequired", "channelNotFound"}:
                raise NoYouTubeChannelError(
                    "The authenticated Google account does not have an active YouTube channel."
                ) from exc
            if status == 404:
                if is_channel:
                    raise ChannelUnavailableError(
                        "Requested YouTube channel was not found (HTTP 404)."
                    ) from exc
                raise VideoUnavailableError(
                    "Requested YouTube resource was not found (HTTP 404)."
                ) from exc
            if status == 429:
                raise RateLimitedError("YouTube Data API rate limit exceeded (HTTP 429).") from exc
            if status == 503:
                raise UpstreamUnavailableError(
                    "YouTube Data API service temporarily unavailable (HTTP 503)."
                ) from exc
            raise UpstreamFailureError(
                f"YouTube Data API returned an upstream error (HTTP {status or 'unknown'})."
            ) from exc
        except FocusListError:
            raise
        except Exception as exc:
            raise UpstreamFailureError(
                f"Unexpected failure executing YouTube API '{endpoint_name}'."
            ) from exc

        if not isinstance(response, dict):
            raise UpstreamFailureError(
                f"Malformed response payload from YouTube API '{endpoint_name}'."
            )
        return response

    def _map_video_item(self, item: dict[str, Any]) -> VideoRecord | None:
        """Map a YouTube `videos.list` item into a normalized VideoRecord."""
        vid = item.get("id")
        if isinstance(vid, dict):
            vid = vid.get("videoId")
        if not isinstance(vid, str) or not vid:
            return None

        snippet = item.get("snippet") or {}
        content = item.get("contentDetails") or {}
        status = item.get("status") or {}
        stats = item.get("statistics") or {}

        # Private/deleted placeholders lack usable public status
        privacy = status.get("privacyStatus")
        if privacy in {"private", "deleted"}:
            return None

        dur_iso_raw = content.get("duration")
        dur_seconds: int | None = None
        if isinstance(dur_iso_raw, str) and dur_iso_raw:
            try:
                dur_seconds = parse_duration_seconds(dur_iso_raw)
            except FocusListError:
                dur_seconds = None

        live_flag = snippet.get("liveBroadcastContent")
        live_known = live_flag in ("none", "live", "upcoming")
        lang, lang_prov = select_video_language(
            snippet.get("defaultAudioLanguage"),
            snippet.get("defaultLanguage"),
        )
        caption_raw = content.get("caption")
        has_captions = (
            True if caption_raw == "true" else (False if caption_raw == "false" else None)
        )
        age_restricted = (
            (content.get("contentRating") or {}).get("ytRating") == "ytAgeRestricted"
        )

        record = VideoRecord(
            video_id=vid,
            canonical_url=f"https://www.youtube.com/watch?v={vid}",
            title=sanitize_untrusted_text(snippet.get("title") or ""),
            channel_id=str(snippet.get("channelId") or ""),
            channel_title=sanitize_untrusted_text(snippet.get("channelTitle") or ""),
            description=snippet.get("description"),
            published_at=_parse_optional_utc(snippet.get("publishedAt")),
            duration_seconds=dur_seconds,
            duration_iso=format_duration_iso(dur_seconds) if dur_seconds is not None else None,
            tags=snippet.get("tags"),
            category_id=snippet.get("categoryId"),
            language=lang,
            language_provenance=lang_prov,
            visibility=privacy if privacy in ("public", "unlisted", "private") else None,
            is_live=live_flag == "live" if live_known else None,
            is_upcoming=live_flag == "upcoming" if live_known else None,
            is_age_restricted=age_restricted,
            has_captions=has_captions,
            view_count=_safe_int(stats.get("viewCount")),
            like_count=_safe_int(stats.get("likeCount")),
            untrusted=True,
        )
        return normalise_video_record(record)

    def get_video_details(self, video_ids: list[str]) -> list[VideoRecord]:
        self.call_counts["get_video_details"] += 1
        self.requests += 1
        service = self._ensure_service()

        deduped = list(dict.fromkeys(vid for vid in video_ids if vid))
        results: list[VideoRecord] = []
        for start in range(0, len(deduped), _MAX_BATCH_SIZE):
            batch = deduped[start : start + _MAX_BATCH_SIZE]
            req = service.videos().list(
                part="snippet,contentDetails,status,statistics",
                id=",".join(batch),
                maxResults=len(batch),
            )
            resp = self._execute_request("videos.list", req)
            for item in resp.get("items", []):
                if isinstance(item, dict):
                    mapped = self._map_video_item(item)
                    if mapped is not None:
                        results.append(mapped)
        return results

    def search_candidates(self, query: str, max_results: int = 50) -> list[VideoRecord]:
        self.call_counts["search_candidates"] += 1
        self.requests += 1
        cap = max(1, min(max_results, 150))
        ids = self._search_ids(query, cap)
        return self.get_video_details(ids) if ids else []

    def search_video_ids(self, query: str, max_results: int = 50) -> list[str]:
        if max_results <= 0:
            return []
        self.call_counts["search_video_ids"] += 1
        self.requests += 1
        return self._search_ids(query, min(max_results, _MAX_BATCH_SIZE), kind="video", id_field="videoId")

    def search_channel_ids(self, query: str, max_results: int = 50) -> list[str]:
        if max_results <= 0:
            return []
        self.call_counts["search_channel_ids"] += 1
        self.requests += 1
        return self._search_ids(
            query, min(max_results, _MAX_BATCH_SIZE), kind="channel", id_field="channelId"
        )

    def _search_ids(
        self,
        query: str,
        cap: int,
        *,
        kind: str = "video",
        id_field: str = "videoId",
    ) -> list[str]:
        service = self._ensure_service()
        collected_ids: list[str] = []
        page_token: str | None = None
        pages_used = 0
        max_pages = max(1, (cap + _MAX_BATCH_SIZE - 1) // _MAX_BATCH_SIZE)

        while len(collected_ids) < cap and pages_used < max_pages:
            page_size = min(_MAX_BATCH_SIZE, cap - len(collected_ids))
            kwargs: dict[str, Any] = {
                "part": "snippet",
                "q": query,
                "type": kind,
                "maxResults": page_size,
            }
            if page_token:
                kwargs["pageToken"] = page_token
            resp = self._execute_request("search.list", service.search().list(**kwargs))
            pages_used += 1
            for item in resp.get("items", []):
                found_id = (item.get("id") or {}).get(id_field) if isinstance(item, dict) else None
                if isinstance(found_id, str) and found_id and found_id not in collected_ids:
                    collected_ids.append(found_id)
                    if len(collected_ids) >= cap:
                        break
            page_token = resp.get("nextPageToken")
            if not page_token:
                break

        return collected_ids

    def _map_channel_item(self, item: dict[str, Any]) -> ChannelRecord:
        cid = str(item.get("id") or "")
        snippet = item.get("snippet") or {}
        stats = item.get("statistics") or {}
        topics = (item.get("topicDetails") or {}).get("topicCategories") or []
        hidden = bool(stats.get("hiddenSubscriberCount", False))
        record = ChannelRecord(
            channel_id=cid,
            canonical_url=f"https://www.youtube.com/channel/{cid}",
            title=sanitize_untrusted_text(snippet.get("title") or ""),
            handle=snippet.get("customUrl"),
            description=snippet.get("description"),
            language=snippet.get("defaultLanguage"),
            language_provenance="metadata" if snippet.get("defaultLanguage") else "unknown",
            topic_categories=[str(t) for t in topics],
            subscriber_count=None if hidden else _safe_int(stats.get("subscriberCount")),
            video_count=_safe_int(stats.get("videoCount")),
            hidden_subscriber_count=hidden,
            untrusted=True,
        )
        return normalise_channel_record(record)

    def get_channel_details(
        self,
        channel_id: str | None = None,
        handle: str | None = None,
    ) -> ChannelRecord | None:
        self.call_counts["get_channel_details"] += 1
        self.requests += 1
        service = self._ensure_service()

        kwargs: dict[str, Any] = {"part": "snippet,statistics,topicDetails"}
        if channel_id:
            kwargs["id"] = channel_id
        elif handle:
            kwargs["forHandle"] = handle if handle.startswith("@") else f"@{handle}"
        else:
            return None

        resp = self._execute_request(
            "channels.list", service.channels().list(**kwargs), is_channel=True
        )
        items = resp.get("items", [])
        if not items or not isinstance(items[0], dict):
            return None
        return self._map_channel_item(items[0])

    def get_channels_details(self, channel_ids: list[str]) -> list[ChannelRecord]:
        clean_ids = list(dict.fromkeys(cid for cid in channel_ids if cid))
        if not clean_ids:
            return []
        self.call_counts["get_channels_details"] += 1
        self.requests += 1
        service = self._ensure_service()
        records: list[ChannelRecord] = []
        for idx in range(0, len(clean_ids), _MAX_BATCH_SIZE):
            batch = clean_ids[idx : idx + _MAX_BATCH_SIZE]
            resp = self._execute_request(
                "channels.list",
                service.channels().list(
                    part="snippet,statistics,topicDetails",
                    id=",".join(batch),
                ),
                is_channel=True,
            )
            for item in resp.get("items", []):
                if isinstance(item, dict):
                    records.append(self._map_channel_item(item))
        return records

    def get_channel_recent_uploads(
        self,
        channel_id: str,
        max_results: int = 20,
    ) -> list[VideoRecord]:
        self.call_counts["get_channel_recent_uploads"] += 1
        self.requests += 1
        ids = self._channel_upload_ids(channel_id, max(1, min(max_results, _MAX_BATCH_SIZE)))
        return self.get_video_details(ids) if ids else []

    def get_channels_recent_uploads(
        self, channel_ids: list[str], max_results: int = 20,
    ) -> dict[str, list[VideoRecord]]:
        ids = list(dict.fromkeys(channel_ids))
        cap = max(1, min(max_results, _MAX_BATCH_SIZE))
        if not ids:
            return {}
        self.call_counts["get_channels_recent_uploads"] += 1
        self.requests += 1
        upload_playlists = self._upload_playlists(ids)
        video_ids_by_channel = {
            cid: self._upload_playlist_video_ids(upload_playlists[cid], cap)
            for cid in ids if cid in upload_playlists
        }
        all_ids = list(dict.fromkeys(vid for videos in video_ids_by_channel.values() for vid in videos))
        by_id = {video.video_id: video for video in self.get_video_details(all_ids)}
        return {
            cid: [by_id[vid] for vid in videos if vid in by_id]
            for cid, videos in video_ids_by_channel.items()
        }

    def get_channel_upload_ids(self, channel_id: str, max_results: int = 50) -> list[str]:
        if max_results <= 0:
            return []
        self.call_counts["get_channel_upload_ids"] += 1
        self.requests += 1
        return self._channel_upload_ids(channel_id, min(max_results, _MAX_BATCH_SIZE))

    def _channel_upload_ids(self, channel_id: str, cap: int) -> list[str]:
        playlist = self._upload_playlists([channel_id]).get(channel_id)
        return self._upload_playlist_video_ids(playlist, cap) if playlist else []

    def _upload_playlists(self, channel_ids: list[str]) -> dict[str, str]:
        service = self._ensure_service()
        uploads: dict[str, str] = {}
        for offset in range(0, len(channel_ids), _MAX_BATCH_SIZE):
            batch = channel_ids[offset : offset + _MAX_BATCH_SIZE]
            response = self._execute_request(
                "channels.list",
                service.channels().list(part="contentDetails", id=",".join(batch)),
                is_channel=True,
            )
            for item in response.get("items", []):
                if not isinstance(item, dict):
                    continue
                cid = item.get("id")
                playlist = (
                    ((item.get("contentDetails") or {}).get("relatedPlaylists") or {}).get("uploads")
                )
                if cid in batch and isinstance(playlist, str) and playlist:
                    uploads[cid] = playlist
        return uploads

    def _upload_playlist_video_ids(self, uploads_id: str, cap: int) -> list[str]:
        service = self._ensure_service()
        pl_resp = self._execute_request(
            "playlistItems.list",
            service.playlistItems().list(
                part="snippet,contentDetails", playlistId=uploads_id, maxResults=cap
            ),
        )
        video_ids = [
            str(it.get("contentDetails", {}).get("videoId") or "")
            for it in pl_resp.get("items", [])
            if isinstance(it, dict)
        ]
        return [vid for vid in video_ids if vid][:cap]

    def get_user_likes(
        self,
        account_id: str,
        max_results: int = 200,
    ) -> list[AccountActivityRecord]:
        self.call_counts["get_user_likes"] += 1
        self.requests += 1
        service = self._ensure_service()

        cap = max(1, min(max_results, 200))
        records: list[AccountActivityRecord] = []
        page_token: str | None = None
        pages = 0
        max_pages = (cap + _MAX_BATCH_SIZE - 1) // _MAX_BATCH_SIZE

        while len(records) < cap and pages < max_pages:
            kwargs: dict[str, Any] = {
                "part": "snippet",
                "myRating": "like",
                "maxResults": min(_MAX_BATCH_SIZE, cap - len(records)),
            }
            if page_token:
                kwargs["pageToken"] = page_token
            resp = self._execute_request("videos.list", service.videos().list(**kwargs))
            pages += 1
            for item in resp.get("items", []):
                if not isinstance(item, dict):
                    continue
                vid = item.get("id")
                snippet = item.get("snippet") or {}
                if isinstance(vid, str) and vid:
                    # YouTube myRating='like' omits like-event timestamps (TBD-3)
                    records.append(
                        normalise_activity_record(
                            AccountActivityRecord(
                                item_id=vid,
                                activity_type="like",
                                account_id=account_id,
                                timestamp=None,
                                timestamp_provenance="unknown",
                                channel_id=snippet.get("channelId"),
                            )
                        )
                    )
                    if len(records) >= cap:
                        break
            page_token = resp.get("nextPageToken")
            if not page_token:
                break
        return records

    def get_user_subscriptions(
        self,
        account_id: str,
        max_results: int = 200,
    ) -> list[AccountActivityRecord]:
        self.call_counts["get_user_subscriptions"] += 1
        self.requests += 1
        service = self._ensure_service()

        cap = max(1, min(max_results, 200))
        records: list[AccountActivityRecord] = []
        page_token: str | None = None
        pages = 0
        max_pages = (cap + _MAX_BATCH_SIZE - 1) // _MAX_BATCH_SIZE

        while len(records) < cap and pages < max_pages:
            kwargs: dict[str, Any] = {
                "part": "snippet",
                "mine": True,
                "maxResults": min(_MAX_BATCH_SIZE, cap - len(records)),
            }
            if page_token:
                kwargs["pageToken"] = page_token
            resp = self._execute_request(
                "subscriptions.list", service.subscriptions().list(**kwargs)
            )
            pages += 1
            for item in resp.get("items", []):
                if not isinstance(item, dict):
                    continue
                snippet = item.get("snippet") or {}
                cid = (snippet.get("resourceId") or {}).get("channelId")
                ts = _parse_optional_utc(snippet.get("publishedAt"))
                if isinstance(cid, str) and cid:
                    records.append(
                        normalise_activity_record(
                            AccountActivityRecord(
                                item_id=cid,
                                activity_type="subscription",
                                account_id=account_id,
                                timestamp=ts,
                                timestamp_provenance="genuine" if ts is not None else "unknown",
                                channel_id=cid,
                            )
                        )
                    )
                    if len(records) >= cap:
                        break
            page_token = resp.get("nextPageToken")
            if not page_token:
                break
        return records

    def get_user_playlists(
        self,
        account_id: str,
        max_results: int = 50,
    ) -> list[dict[str, Any]]:
        self.call_counts["get_user_playlists"] += 1
        self.requests += 1
        service = self._ensure_service()

        cap = max(1, min(max_results, _MAX_BATCH_SIZE))
        resp = self._execute_request(
            "playlists.list",
            service.playlists().list(part="snippet,contentDetails,status", mine=True, maxResults=cap),
        )
        playlists: list[dict[str, Any]] = []
        for item in resp.get("items", [])[:cap]:
            if not isinstance(item, dict):
                continue
            snippet = item.get("snippet") or {}
            content = item.get("contentDetails") or {}
            status = item.get("status") or {}
            playlists.append(
                {
                    "playlist_id": str(item.get("id") or ""),
                    "title": sanitize_untrusted_text(snippet.get("title") or ""),
                    "item_count": _safe_int(content.get("itemCount")) or 0,
                    "privacy": str(status.get("privacyStatus") or "private"),
                }
            )
        return playlists

    def get_playlist_items(
        self,
        playlist_id: str,
        max_results: int = 100,
    ) -> list[AccountActivityRecord]:
        self.call_counts["get_playlist_items"] += 1
        self.requests += 1
        service = self._ensure_service()
        cap = max(1, min(max_results, 100))
        records: list[AccountActivityRecord] = []
        page_token: str | None = None

        for _ in range((cap + _MAX_BATCH_SIZE - 1) // _MAX_BATCH_SIZE):
            page_size = min(_MAX_BATCH_SIZE, cap - len(records))
            kwargs: dict[str, Any] = {
                "part": "snippet,contentDetails",
                "playlistId": playlist_id,
                "maxResults": page_size,
            }
            if page_token:
                kwargs["pageToken"] = page_token
            resp = self._execute_request("playlistItems.list", service.playlistItems().list(**kwargs))
            for item in resp.get("items", []):
                if not isinstance(item, dict):
                    continue
                snippet = item.get("snippet") or {}
                content = item.get("contentDetails") or {}
                vid = content.get("videoId") or (snippet.get("resourceId") or {}).get("videoId")
                if isinstance(vid, str) and vid:
                    ts = _parse_optional_utc(snippet.get("publishedAt"))
                    records.append(
                        AccountActivityRecord(
                            item_id=vid,
                            activity_type="playlist_entry",
                            account_id="authenticated",
                            timestamp=ts,
                            timestamp_provenance="genuine" if ts is not None else "unknown",
                            channel_id=snippet.get("videoOwnerChannelId"),
                            playlist_id=playlist_id,
                            playlist_item_id=str(item.get("id") or "") or None,
                        )
                    )
                    if len(records) >= cap:
                        break
            page_token = resp.get("nextPageToken")
            if not page_token or len(records) >= cap:
                break
        return records

    def get_playlist_info(self, playlist_id: str) -> PlaylistInfo:
        self.call_counts["get_playlist_info"] += 1
        self.requests += 1
        service = self._ensure_service()
        response = self._execute_request(
            "playlists.list", service.playlists().list(part="contentDetails", id=playlist_id),
            is_playlist=True,
        )
        for item in response.get("items", ()):
            if isinstance(item, dict) and item.get("id") == playlist_id:
                return PlaylistInfo(_safe_int((item.get("contentDetails") or {}).get("itemCount")))
        raise FocusListError(ErrorCode.PLAYLIST_UNAVAILABLE)

    def get_playlist_page(
        self, playlist_id: str, page_token: str | None = None, *, page_size: int = 50,
    ) -> PlaylistPage:
        self.call_counts["get_playlist_page"] += 1
        self.requests += 1
        service = self._ensure_service()
        limit = max(1, min(page_size, _MAX_BATCH_SIZE))
        parameters: dict[str, Any] = {
            "part": "snippet,contentDetails", "playlistId": playlist_id, "maxResults": limit,
        }
        if page_token:
            parameters["pageToken"] = page_token
        response = self._execute_request(
            "playlistItems.list", service.playlistItems().list(**parameters), is_playlist=True,
        )
        rows = response.get("items")
        if not isinstance(rows, list):
            raise UpstreamFailureError("Missing playlist page data.")
        entries = []
        for row in rows[:limit]:
            if not isinstance(row, dict):
                entries.append(PlaylistEntry())
                continue
            snippet = row.get("snippet") or {}
            content = row.get("contentDetails") or {}
            video_id = content.get("videoId") or (snippet.get("resourceId") or {}).get("videoId")
            title = str(snippet.get("title") or "").strip().casefold()
            hint: Literal["private", "deleted"] | None = None
            if title == "private video":
                hint = "private"
            elif title == "deleted video":
                hint = "deleted"
            entries.append(PlaylistEntry(
                video_id=video_id if isinstance(video_id, str) and video_id else None,
                availability_hint=hint,
            ))
        token = response.get("nextPageToken")
        if token is not None and not isinstance(token, str):
            raise UpstreamFailureError("Invalid playlist pagination metadata.")
        return PlaylistPage(tuple(entries), token or None)

    def get_categories(self, region_code: str = "US") -> list[dict[str, Any]]:
        self.call_counts["get_categories"] += 1
        self.requests += 1
        service = self._ensure_service()

        resp = self._execute_request(
            "videoCategories.list",
            service.videoCategories().list(part="snippet", regionCode=region_code),
        )
        categories: list[dict[str, Any]] = []
        for item in resp.get("items", []):
            if isinstance(item, dict):
                categories.append(
                    {
                        "id": str(item.get("id") or ""),
                        "title": sanitize_untrusted_text(
                            (item.get("snippet") or {}).get("title") or ""
                        ),
                    }
                )
        return categories

    def check_channel_eligibility(self, account_id: str) -> bool:
        return bool(self.owned_channel_ids(account_id))

    def owned_channel_ids(self, account_id: str) -> tuple[str, ...]:
        self.call_counts["check_channel_eligibility"] += 1
        self.requests += 1
        service = self._ensure_service()

        resp = self._execute_request(
            "channels.list",
            service.channels().list(part="id", mine=True),
            is_channel=True,
        )
        return tuple(sorted({
            item["id"] for item in resp.get("items", [])
            if isinstance(item, dict) and isinstance(item.get("id"), str) and item["id"]
        }))

    def require_channel_eligibility(self, account_id: str) -> bool:
        """Verify the authorized user owns an active YouTube channel or raise NO_YOUTUBE_CHANNEL."""
        if not self.check_channel_eligibility(account_id):
            raise NoYouTubeChannelError(
                "The authenticated Google account does not have an active YouTube channel."
            )
        return True

    def _execute_write_request(
        self,
        endpoint_name: str,
        request_obj: Any,
        *,
        playlist_id: str | None = None,
        video_id: str | None = None,
        position: int | None = None,
    ) -> Any:
        """Execute a bounded write mutation, distinguishing known rejections from ambiguous timeouts."""
        try:
            return self._execute_request(endpoint_name, request_obj)
        except (NetworkTimeoutError, UpstreamFailureError, UpstreamUnavailableError) as exc:
            raise AmbiguousWriteError(
                endpoint_name,
                playlist_id=playlist_id,
                video_id=video_id,
                position=position,
            ) from exc

    def _require_write_context(
        self,
        write_context: WriteAuthorizationContext | None,
        *,
        allowed_actions: set[str],
    ) -> WriteAuthorizationContext:
        if write_context is None:
            raise AuthRequiredError(
                "Playlist write primitives require a verified WriteAuthorizationContext."
            )
        if write_context.action_kind not in allowed_actions:
            raise InvalidArgumentsError(
                f"Write context action '{write_context.action_kind}' is not valid for this operation."
            )
        return write_context

    def create_playlist(
        self,
        title: str,
        description: str,
        privacy: str = "private",
        *,
        write_context: WriteAuthorizationContext | None = None,
    ) -> str:
        ctx = self._require_write_context(write_context, allowed_actions={"create"})
        approved_title = ctx.approved_title
        approved_privacy = ctx.approved_privacy
        if approved_privacy not in {"private", "unlisted", "public"}:
            raise InvalidArgumentsError("Playlist visibility must be private, unlisted, or public.")

        self.call_counts["create_playlist"] += 1
        self.requests += 1
        service = self._ensure_service(require_write=True, write_context=ctx)

        body = {
            "snippet": {
                "title": approved_title,
                "description": description,
            },
            "status": {
                "privacyStatus": approved_privacy,
            },
        }
        resp = self._execute_write_request(
            "playlists.insert",
            service.playlists().insert(part="snippet,status", body=body),
        )
        playlist_id = resp.get("id")
        if not isinstance(playlist_id, str) or not playlist_id.strip():
            raise AmbiguousWriteError("playlists.insert")
        self.writes += 1
        return playlist_id.strip()

    def insert_playlist_item(
        self,
        playlist_id: str,
        video_id: str,
        position: int | None = None,
        *,
        write_context: WriteAuthorizationContext | None = None,
    ) -> str:
        ctx = self._require_write_context(write_context, allowed_actions={"create", "resume"})
        if not isinstance(playlist_id, str) or not playlist_id.strip():
            raise InvalidArgumentsError("playlist_id is required for playlist item insertion.")
        if not isinstance(video_id, str) or not video_id.strip():
            raise InvalidArgumentsError("video_id is required for playlist item insertion.")
        if position is not None and (isinstance(position, bool) or position < 0):
            raise InvalidArgumentsError("position must be a non-negative integer.")
        if not ctx.permits_insertion(playlist_id, video_id, position):
            raise InvalidArgumentsError("The video, target or position differs from the approved action.")

        self.call_counts["insert_playlist_item"] += 1
        self.requests += 1
        service = self._ensure_service(require_write=True, write_context=ctx)

        snippet: dict[str, Any] = {
            "playlistId": playlist_id.strip(),
            "resourceId": {
                "kind": "youtube#video",
                "videoId": video_id.strip(),
            },
        }
        if position is not None:
            snippet["position"] = position

        resp = self._execute_write_request(
            "playlistItems.insert",
            service.playlistItems().insert(part="snippet", body={"snippet": snippet}),
            playlist_id=playlist_id,
            video_id=video_id,
            position=position,
        )
        item_id = resp.get("id")
        if not isinstance(item_id, str) or not item_id.strip():
            raise AmbiguousWriteError(
                "playlistItems.insert", playlist_id=playlist_id, video_id=video_id, position=position,
            )
        self.writes += 1
        return item_id.strip()

    def delete_playlist(
        self,
        playlist_id: str,
        *,
        write_context: WriteAuthorizationContext | None = None,
    ) -> bool:
        ctx = self._require_write_context(write_context, allowed_actions={"undo"})
        if ctx.target_playlist_id != playlist_id:
            raise InvalidArgumentsError(
                "Target playlist_id does not match the approved undo proposal."
            )

        self.call_counts["delete_playlist"] += 1
        self.requests += 1
        service = self._ensure_service(require_write=True, write_context=ctx)

        from googleapiclient.errors import HttpError

        self.network_attempts += 1
        if self._attempt_observer is not None:
            self._attempt_observer("playlists.delete", 1)

        try:
            service.playlists().delete(id=playlist_id).execute()
        except TimeoutError as exc:
            raise AmbiguousWriteError("playlists.delete", playlist_id=playlist_id) from exc
        except HttpError as exc:
            status, reason = _extract_http_error_info(exc)
            if status == 401:
                raise AuthExpiredError(
                    "OAuth access token was rejected (HTTP 401). Re-authenticate."
                ) from exc
            if status == 403 and reason in {"quotaExceeded", "dailyLimitExceeded"}:
                raise QuotaExhaustedError("YouTube Data API daily quota exhausted (HTTP 403).") from exc
            if status == 403 and reason in {"rateLimitExceeded", "userRateLimitExceeded"}:
                raise RateLimitedError("YouTube Data API rate limit exceeded (HTTP 403).") from exc
            if status == 403:
                raise AuthRequiredError(
                    "Insufficient permission to delete playlist (HTTP 403)."
                ) from exc
            if status == 404:
                raise VideoUnavailableError("Target playlist was not found (HTTP 404).") from exc
            if status in {500, 503}:
                raise AmbiguousWriteError("playlists.delete", playlist_id=playlist_id) from exc
            raise UpstreamFailureError(
                f"YouTube playlists.delete failed (HTTP {status or 'unknown'})."
            ) from exc
        self.writes += 1
        return True

    def list_playlist_items_for_reconciliation(
        self,
        playlist_id: str,
        max_results: int = 50,
    ) -> list[str]:
        """Read-only reconciliation helper returning video IDs currently present in playlist_id."""
        service = self._ensure_service()
        cap = max(1, min(max_results, _MAX_BATCH_SIZE))
        resp = self._execute_request(
            "playlistItems.list",
            service.playlistItems().list(
                part="snippet,contentDetails",
                playlistId=playlist_id,
                maxResults=cap,
            ),
        )
        if resp.get("nextPageToken") or not isinstance(resp.get("items"), list):
            raise InvalidArgumentsError("Could not verify the complete playlist for recovery.")
        ids: list[str] = []
        for index, item in enumerate(resp["items"]):
            if not isinstance(item, dict):
                raise InvalidArgumentsError("Playlist position could not be verified for recovery.")
            snippet = item.get("snippet") or {}
            video_id = (item.get("contentDetails") or {}).get("videoId")
            if snippet.get("position") != index or not isinstance(video_id, str) or not video_id:
                raise InvalidArgumentsError("Playlist position could not be verified for recovery.")
            ids.append(video_id)
        return ids

    def find_created_playlist(self, title: str, description: str, privacy: str) -> str | None:
        service = self._ensure_service()
        resp = self._execute_request(
            "playlists.list",
            service.playlists().list(part="snippet,status", mine=True, maxResults=25),
        )
        ids = [
            row["id"] for row in resp.get("items", [])
            if isinstance(row, dict) and isinstance(row.get("id"), str)
            and (row.get("snippet") or {}).get("title") == title
            and (row.get("snippet") or {}).get("description") == description
            and (row.get("status") or {}).get("privacyStatus") == privacy
        ]
        return ids[0] if len(ids) == 1 else None
