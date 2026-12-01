"""Measure the C22 SRS performance targets in synthetic fixture mode."""

from __future__ import annotations

import asyncio
import json
import math
import os
import platform
import resource
import sys
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Any

from focuslist.clock import FakeClock
from focuslist.config import Settings
from focuslist.context import RequestContext
from focuslist.curation.approval import PlaylistApprovals
from focuslist.curation.constraints import validate_proposal_arguments
from focuslist.curation.execution import PlaylistExecution
from focuslist.curation.proposals import propose_playlist_action
from focuslist.curation.solver import solve_playlist
from focuslist.discovery.engagement import EngagementService
from focuslist.discovery.evaluate_ranking import benchmark as rank_benchmark
from focuslist.platform.auth import AuthManager, MemoryCredentialStore
from focuslist.platform.fixture_provider import FixtureVideoProvider
from focuslist.platform.gateway import ProviderGateway
from focuslist.platform.storage import FocusListStorage
from focuslist.types import VideoRecord
from tests.mcp_harness import McpStdioTestClient

NOW = datetime(2026, 11, 30, tzinfo=UTC)
TIMESTAMP = "2026-11-17T17:00:00Z"
ACCOUNT = "fixture_learner"


def _video(index: int, seconds: int = 240) -> VideoRecord:
    video_id = f"rec_{index:07d}"
    return VideoRecord(
        video_id=video_id, canonical_url=f"https://www.youtube.com/watch?v={video_id}",
        title=f"Recursion Lecture Chapter {index:03d}", channel_id=f"UC{index // 3:022d}",
        channel_title=f"Fixture Channel {index // 3}", description="Recursion examples",
        tags=["recursion"], duration_seconds=seconds, language="en", published_at=NOW,
    )


def _write_json(directory: Path, name: str, payload: object) -> None:
    (directory / f"sample_{name}.json").write_text(json.dumps(payload), encoding="utf-8")


def _gateway(directory: Path) -> tuple[ProviderGateway, RequestContext]:
    clock = FakeClock(NOW)
    cfg = Settings(provider="fixture", fixture_dir=directory, db_path=directory / "bench.db")
    storage = FocusListStorage(cfg.db_path, clock=clock)
    fixture = FixtureVideoProvider(directory)
    gateway = ProviderGateway(fixture, storage=storage, settings=cfg, clock=clock)
    return gateway, RequestContext(settings=cfg, clock=clock)


def _analysis_memory(directory: Path) -> None:
    """Run FR-4 with 200 likes, 200 subscriptions and 200 playlist entries."""
    ids = [f"UC{i:022d}" for i in range(200)]
    playlists = [f"PL{i:024d}" for i in range(2)]
    videos = [_video(i) for i in range(400)]
    _write_json(directory, "videos", [video.model_dump(mode="json") for video in videos])
    _write_json(directory, "channels", [
        {"channel_id": cid, "canonical_url": f"https://www.youtube.com/channel/{cid}",
         "title": f"Fixture channel {i}"} for i, cid in enumerate(ids)
    ])
    activity = {
        "account_id": ACCOUNT, "timestamp": TIMESTAMP, "timestamp_provenance": "genuine",
    }
    _write_json(directory, "likes", [
        {**activity, "item_id": video.video_id, "activity_type": "like"} for video in videos[:200]
    ])
    _write_json(directory, "subscriptions", [
        {**activity, "item_id": cid, "activity_type": "subscription"} for cid in ids
    ])
    _write_json(directory, "playlists", [{"playlist_id": pid} for pid in playlists])
    _write_json(directory, "playlist_items", {
        pid: [
            {**activity, "item_id": videos[200 + n * 100 + i].video_id,
             "activity_type": "playlist_entry", "playlist_id": pid,
             "playlist_item_id": f"{pid}_item_{i}"}
            for i in range(100)
        ]
        for n, pid in enumerate(playlists)
    })
    gateway, ctx = _gateway(directory)
    service = EngagementService(gateway, ctx)
    result = service.tool_response(
        lambda: service.analyse(["likes", "subscriptions", "playlists"], period_days=30)
    )["result"]
    if result["observation_count"] != 600 or gateway.writes != 0:
        raise RuntimeError("Expected 600 synthetic observations and zero writes.")


async def _startup(directory: Path) -> float:
    client = McpStdioTestClient(
        fixture_dir=directory, extra_env={
            "FOCUSLIST_DB_PATH": str(directory / "stdio.db"),
            "FOCUSLIST_AUTH_STORE_DIR": str(directory / "stdio-auth"),
        },
    )
    before = perf_counter()
    try:
        async with client:
            return perf_counter() - before
    finally:
        client.cleanup_stderr()


def _measure_all(root: Path) -> dict[str, Any]:
    analysis_dir = root / "engagement"
    analysis_dir.mkdir()
    _analysis_memory(analysis_dir)
    # Linux ru_maxrss is a process high-water mark in KiB, including the interpreter and imports.
    memory_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024 / 1_000_000

    ranking = rank_benchmark()
    constraints = {"topic": "recursion", "target_duration": "PT2H", "max_item_duration": "PT20M"}
    candidates = [_video(i) for i in range(200)]
    before = perf_counter()
    solution = solve_playlist(candidates, validate_proposal_arguments(constraints), now=NOW)
    solver_s = perf_counter() - before
    if not solution.feasible or solution.total_duration_seconds != 7200:
        raise RuntimeError("Expected a feasible 120-minute playlist.")

    curation_dir = root / "curation"
    curation_dir.mkdir()
    _write_json(curation_dir, "videos", [_video(i, 600).model_dump(mode="json") for i in range(12)])
    gateway, ctx = _gateway(curation_dir)
    args = {"video_id": "rec_0000000"}
    gateway.storage.set_cache("c22_lookup", args, "video", candidates[0].model_dump(mode="json"))
    lookup_ms = []
    for _ in range(100):
        before = perf_counter()
        value = gateway.storage.get_cache("c22_lookup", args, category="video")
        lookup_ms.append((perf_counter() - before) * 1000)
        if value is None:
            raise RuntimeError("Benchmark cache lookup unexpectedly missed.")
    cache_p95 = sorted(lookup_ms)[math.ceil(0.95 * len(lookup_ms)) - 1]
    startup_s = asyncio.run(_startup(curation_dir))

    approvals = PlaylistApprovals(
        gateway.storage,
        AuthManager(settings=ctx.settings, storage=gateway.storage,
                    credential_store=MemoryCredentialStore()),
        ctx,
    )
    before = perf_counter()
    proposal = propose_playlist_action(
        constraints, provider=gateway, context=ctx, approvals=approvals
    )["result"]
    proposal_s = perf_counter() - before
    if proposal["status"] != "PROPOSED" or gateway.writes != 0:
        raise RuntimeError("Expected a read-only proposal.")
    token = proposal["confirmation_token"]
    action = approvals.load(proposal["proposal_id"], token=token)
    approvals.record_human_decision(action, True)
    pacing_s = 0.0

    def advance(seconds: float) -> None:
        nonlocal pacing_s
        gateway.clock.advance(seconds)  # type: ignore[attr-defined]
        pacing_s += seconds

    execution = PlaylistExecution(approvals, gateway, sleep=advance)
    confirmation_context = RequestContext(settings=ctx.settings, clock=gateway.clock)
    before = perf_counter()
    confirmed = execution.confirm(action, token, confirmation_context)
    confirm_processing_s = perf_counter() - before
    items = proposal["item_count"]
    if confirmed["status"] != "CREATED" or gateway.writes != 1 + items or pacing_s < items:
        raise RuntimeError("Expected one ordered fixture write sequence with one-second pacing.")

    checks = {
        "ranking_p95_ms": (ranking["p95_ms"], 500),
        "selection_200_candidates_120_min_s": (solver_s, 2),
        "cache_lookup_p95_ms": (cache_p95, 50),
        "stdio_startup_s": (startup_s, 3),
        "analysis_600_peak_rss_mb": (memory_mb, 300),
        "proposal_processing_s": (proposal_s, 3),
        "confirmation_processing_plus_pacing_s": (confirm_processing_s + pacing_s, 1.5 * items + 5),
    }
    return {
        "environment": {"platform": platform.platform(), "python": platform.python_version()},
        "mode": "synthetic fixture",
        "ranking": ranking,
        "cache_lookup_runs": len(lookup_ms),
        "analysis_observations": 600,
        "confirmation": {"item_count": items, "fixture_writes": gateway.writes,
                         "processing_s": confirm_processing_s, "fake_clock_pacing_s": pacing_s},
        "checks": {
            name: {"measured": round(value, 3), "maximum": limit, "passed": value <= limit}
            for name, (value, limit) in checks.items()
        },
    }


def main() -> int:
    if sys.platform != "linux" or os.environ.get("FOCUSLIST_PROVIDER") != "fixture":
        raise SystemExit("Use Linux with FOCUSLIST_PROVIDER=fixture for the release benchmark.")
    with TemporaryDirectory(prefix="focuslist-benchmark-") as directory:
        report = _measure_all(Path(directory))
    print(json.dumps(report, indent=2))
    return 0 if all(check["passed"] for check in report["checks"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
