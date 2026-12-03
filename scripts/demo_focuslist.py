"""Exercise every MCP endpoint with a self-contained synthetic course demo."""

from __future__ import annotations

import asyncio
import json
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from mcp.types import ElicitResult
from pydantic import AnyUrl

from focuslist.skills.playlist_audit import run_playlist_audit
from focuslist.skills.video_to_playlist import run_video_to_playlist_workflow
from tests.mcp_harness import McpStdioTestClient

SEED = "rec_0000000"
PLAYLIST = "PL" + "0" * 24
TARGET = {
    "topic": "recursion", "target_duration": "PT2H", "max_item_duration": "PT20M",
    "language": "en",
}


def write_demo_fixtures(root: Path) -> None:
    root.mkdir()
    channels = [
        {"channel_id": f"UC{n:022d}", "canonical_url": f"https://www.youtube.com/channel/UC{n:022d}",
         "title": f"Recursion Academy {n}", "handle": f"@recursion_academy_{n}", "language": "en",
         "description": "Recursion and graph algorithms", "video_count": 3,
         "recent_upload_ids": [f"rec_{i:07d}" for i in range(n * 3, n * 3 + 3)]}
        for n in range(4)
    ]
    videos = [
        {"video_id": f"rec_{n:07d}", "canonical_url": f"https://www.youtube.com/watch?v=rec_{n:07d}",
         "title": f"Recursion Lecture {n}" if n < 12 else f"Graph Algorithm Workshop {n}",
         "description": "English tutorial with worked examples.",
         "channel_id": channels[(n // 3) % 4]["channel_id"],
         "channel_title": channels[(n // 3) % 4]["title"], "category_id": "27",
         "published_at": "2026-10-01T12:00:00Z", "duration_seconds": 600,
         "language": "en", "visibility": "public", "has_captions": True,
         "is_live": False, "is_upcoming": False, "is_age_restricted": False,
         "tags": ["recursion"] if n < 12 else ["graphs"]}
        for n in range(16)
    ]
    activity = {"account_id": "fixture_learner", "timestamp_provenance": "genuine"}
    files = {
        "videos": videos,
        "channels": channels,
        "likes": [
            {**activity, "item_id": SEED, "activity_type": "like",
             "timestamp": "2026-11-14T12:00:00Z"},
        ],
        "subscriptions": [
            {**activity, "item_id": channels[0]["channel_id"], "activity_type": "subscription",
             "timestamp": "2026-10-05T12:00:00Z"},
        ],
        "playlists": [{"playlist_id": PLAYLIST, "title": "Fixture history", "item_count": 1}],
        "playlist_items": {PLAYLIST: [
            {**activity, "playlist_id": PLAYLIST, "playlist_item_id": "synthetic-position-1",
             "item_id": "rec_0000001", "activity_type": "playlist_entry",
             "timestamp": "2026-11-10T12:00:00Z"},
        ]},
    }
    for name, contents in files.items():
        (root / f"sample_{name}.json").write_text(json.dumps(contents), encoding="utf-8")


@asynccontextmanager
async def connection(
    root: Path, approvals: list[str], *, label: str = "demo", simulate_failure: bool = False,
):
    fixture_args = {
        "FOCUSLIST_DB_PATH": str(root / f"{label}.db"),
        "FOCUSLIST_AUTH_STORE_DIR": str(root / f"{label}-auth"),
    }
    server_args = None
    if label == "recovery":
        server_args = ["-m", "tests.c18_stdio_probe"]
        fixture_args.update({
            "C18_TEST_TRACE": str(root / "recovery.jsonl"),
            "C18_FAILURE": "1" if simulate_failure else "",
            "C18_CLOCK_OFFSET": "0" if simulate_failure else "20",
        })

    async def learner_accepts(_context, params):
        exact_action = json.loads(params.message.split("\n", 1)[1])
        approvals.append(exact_action["action_kind"])
        return ElicitResult(action="accept", content={"approved": True})

    client = McpStdioTestClient(
        fixture_dir=root / "fixtures", extra_env=fixture_args, server_args=server_args,
        elicitation_callback=learner_accepts,
    )
    try:
        async with client:
            yield client
    finally:
        client.cleanup_stderr()


async def demo(root: Path) -> dict[str, Any]:
    write_demo_fixtures(root / "fixtures")
    approvals: list[str] = []
    calls: set[str] = set()

    async with connection(root, approvals) as client:
        async def call(name, arguments):
            calls.add(name)
            return await client.call_tool_json(name, arguments)

        tool_catalog = set(await client.list_tool_names())
        resources = await client.session.list_resources()
        templates = await client.session.list_resource_templates()
        prompts = await client.list_prompt_names()
        for resource in resources.resources:
            content = await client.session.read_resource(resource.uri)
            assert content.contents
            if str(resource.uri) == "focuslist://reference/tools":
                assert "confirm_playlist" in content.contents[0].text
        for prompt in prompts:
            args = {"topic": "recursion"} if prompt == "video-to-playlist" else {"playlist_id": PLAYLIST}
            assert (await client.session.get_prompt(prompt, args)).messages

        quota_initial = (await call("get_quota_status", {}))["result"]["general_units_used"]
        rejected = await call("get_video_details", {"video_url_or_id": SEED, "unexpected": True})
        assert rejected["error"]["code"] == "INVALID_ARGUMENTS"
        assert (await call("get_quota_status", {}))["result"]["general_units_used"] == quota_initial
        assert (await call("auth_status", {}))["meta"]["provider"] == "fixture"
        channel = await call("similar_channels", {
            "channel_url_handle_or_id": "https://www.youtube.com/@recursion_academy_0",
        })
        assert channel["result"]["count"] > 0 and channel["meta"]["quota_used"] <= 25
        sources = ["likes", "subscriptions", "playlists"]
        recommendations = await call("recommend_videos", {"sources": sources, "topic": "recursion"})
        assert recommendations["result"]["count"] > 0 and recommendations["meta"]["quota_used"] <= 40
        engagement = await call("analyse_engagement", {
            "sources": sources, "group_by": "month",
            "period": {"start": "2026-11-01", "end": "2026-11-30"},
            "comparison_period": {"start": "2026-10-01", "end": "2026-10-31"},
        })
        assert engagement["result"]["observation_count"] == 2
        assert engagement["meta"]["search_calls"] == 0

        async def review(proposal):
            assert len(proposal["items"]) == 12 and proposal["total_duration_seconds"] == 7200
            assert proposal["estimated_write_cost"] == 651
            assert not approvals and proposal["writes_executed"] == 0
            uri = AnyUrl(f"focuslist://proposals/{proposal['proposal_id']}")
            review = await client.session.read_resource(uri)
            body = json.loads(review.contents[0].text)
            assert body["ordered_video_ids"] == proposal["ordered_video_ids"]
            assert "confirmation_token" not in body
            return "approve"

        workflow = await run_video_to_playlist_workflow(
            call, seed_video=SEED, approval_decision=review, **TARGET,
        )
        assert workflow["status"] == "COMPLETED"
        assert workflow["analysis"]["total_items"] == 12
        assert workflow["analysis"]["total_duration_seconds"] == 7200
        replay = await call("confirm_playlist", workflow["confirm_payload"])
        assert workflow["created"] == replay["result"] and replay["meta"]["quota_used"] == 0
        playlist_id = workflow["created"]["playlist_id"]
        audit = await run_playlist_audit(call, playlist_id, max_item_length_minutes=8)
        assert audit["status"] == "AUDITED"
        assert audit["audit"]["issues"]
        undo = (await call("undo_playlist", {"playlist_id": playlist_id}))["result"]
        result = await call("confirm_playlist", {
            "proposal_id": undo["proposal_id"], "token": undo["confirmation_token"],
        })
        assert result["result"]["status"] == "UNDONE" and approvals == ["create", "undo"]

    async with connection(root, approvals, label="recovery", simulate_failure=True) as client:
        partial = await run_video_to_playlist_workflow(
            client.call_tool_json, seed_video=SEED, approval_decision=lambda _: "approve",
            **{**TARGET, "target_duration": "PT30M"},
        )
        assert partial["status"] == "PARTIAL" and partial["confirmed_writes"] == 2
    async with connection(root, approvals, label="recovery") as client:
        calls.add("resume_playlist")
        resumed = await client.call_tool_json(
            "resume_playlist", {"proposal_id": partial["proposal"]["proposal_id"]},
        )
        proposal = resumed["result"]
        assert len(proposal["ordered_video_ids"]) == 2
        done = await client.call_tool_json(
            "confirm_playlist", {"proposal_id": proposal["proposal_id"],
                                 "token": proposal["confirmation_token"]},
        )
        assert done["result"]["status"] == "RESUMED" and approvals[-2:] == ["create", "resume"]

    assert calls == tool_catalog, sorted(tool_catalog - calls)
    return {
        "mode": "synthetic fixture",
        "tools_exercised": sorted(calls),
        "static_resources_read": len(resources.resources),
        "resource_templates_exercised": len(templates.resourceTemplates),
        "prompts_invoked": prompts,
        "course_playlist": {"items": 12, "seconds": 7200, "general_units": 651},
        "approval_and_recovery": ["invalid arguments rejected", "created", "replayed without charge",
                                  "audited", "undone", "partial write", "resumed after restart"],
        "youtube_api_calls": 0,
    }


def main() -> None:
    with TemporaryDirectory(prefix="focuslist-demo-") as scratch:
        print(json.dumps(asyncio.run(demo(Path(scratch))), indent=2))


if __name__ == "__main__":
    main()
