"""Verify SK-2 (video-to-playlist) 5-step fixture workflow and 3 SKE-SK2 evaluations over MCP stdio."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from mcp import types
from pydantic import AnyUrl

from focuslist.skills.video_to_playlist import run_video_to_playlist_workflow
from tests.mcp_harness import McpStdioTestClient


@pytest.fixture
def sk2_env(tmp_path: Path):
    trace = tmp_path / "trace.jsonl"
    fixture_dir = tmp_path / "fixtures"
    fixture_dir.mkdir()
    videos = [
        {
            "video_id": f"rec_{n:07d}",
            "canonical_url": f"https://www.youtube.com/watch?v=rec_{n:07d}",
            "title": f"Recursion Lecture {n}",
            "description": "English recursion tutorial.",
            "channel_id": f"UC_group_{n // 3}",
            "channel_title": f"Academy {n // 3}",
            "duration_seconds": 600,
            "visibility": "public",
            "language": "en",
            "has_captions": True,
        }
        for n in range(12)
    ]
    (fixture_dir / "sample_videos.json").write_text(json.dumps(videos), encoding="utf-8")

    def events() -> list[dict]:
        if not trace.exists():
            return []
        return [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]

    def connect(callback=None, *, units: int = 10000, failure: str = ""):
        return McpStdioTestClient(
            server_args=["-m", "tests.c18_stdio_probe"],
            fixture_dir=fixture_dir,
            extra_env={
                "C18_TEST_TRACE": str(trace),
                "C18_FAILURE": failure,
                "FOCUSLIST_DAILY_GENERAL_QUOTA": str(units),
                "FOCUSLIST_DB_PATH": str(tmp_path / "sk2_actions.db"),
                "FOCUSLIST_AUTH_STORE_DIR": str(tmp_path / "sk2_auth"),
            },
            elicitation_callback=callback,
        )

    return connect, events


async def test_ske_sk2_five_step_happy_path_and_resource_registration(sk2_env) -> None:
    """SKE-SK2 Case 1: Full 5-step MCP stdio trace with separate approval and unchanged payload."""
    connect, events = sk2_env
    paused_snapshots: list[dict] = []

    def _approve_after_pause(proposal: dict) -> str:
        paused_snapshots.append(
            {
                "proposal_id": proposal["proposal_id"],
                "ordered_ids": [item["video_id"] for item in proposal["items"]],
                "token": proposal["confirmation_token"],
            }
        )
        # Before returning approval, zero writes must have occurred
        write_ops = [e for e in events() if e["method"] in {"create_playlist", "insert_playlist_item"}]
        assert write_ops == []
        return "approve"

    async def _elicit_accept(_context, _params):
        return types.ElicitResult(action="accept", content={"approved": True})

    async with connect(_elicit_accept) as client:
        skill_res = await client.session.read_resource(AnyUrl("focuslist://skills/video-to-playlist"))
        assert "five-step" in skill_res.contents[0].text.lower()
        prompt_res = await client.session.get_prompt("video-to-playlist", {"topic": "recursion"})
        assert "separate turn" in prompt_res.messages[0].content.text.lower()

        outcome = await run_video_to_playlist_workflow(
            client.call_tool_json,
            seed_video="rec_0000000",
            topic="recursion",
            target_duration="PT30M",
            max_item_duration="PT20M",
            approval_decision=_approve_after_pause,
        )

    assert outcome["status"] == "COMPLETED", outcome
    assert len(paused_snapshots) == 1
    snap = paused_snapshots[0]
    assert outcome["confirm_payload"] == {
        "proposal_id": snap["proposal_id"],
        "token": snap["token"],
    }
    assert outcome["created"]["status"] == "CREATED"
    assert outcome["analysis"]["total_items"] == len(snap["ordered_ids"])

    ev = events()
    created_ops = [e for e in ev if e["method"] == "create_playlist"]
    inserted_ids = [e["video_id"] for e in ev if e["method"] == "insert_playlist_item"]
    assert len(created_ops) == 1
    assert inserted_ids == snap["ordered_ids"]


async def test_ske_sk2_reports_partial_writes_for_the_seeded_proposal(sk2_env) -> None:
    connect, _ = sk2_env
    observed = []

    async def consent(_context, _params):
        return types.ElicitResult(action="accept", content={"approved": True})

    client = connect(consent, failure="1")
    try:
        async with client:
            async def call(name, arguments):
                if name == "propose_playlist":
                    observed.append(arguments["seed"])
                return await client.call_tool_json(name, arguments)

            outcome = await run_video_to_playlist_workflow(
                call, seed_video="https://youtu.be/rec_0000000", topic="recursion",
                target_duration="PT30M", max_item_duration="PT20M",
                approval_decision=lambda _: "approve",
            )
    finally:
        client.cleanup_stderr()
    assert observed == ["rec_0000000"]
    assert outcome["status"] == "PARTIAL" and outcome["confirmed_writes"] == 2
    assert outcome["write_status_uncertain"] is False
    assert outcome["error"]["details"]["next_tool"] == "resume_playlist"


async def test_ske_sk2_decline_and_edit_reproposal_zero_unapproved_writes(sk2_env) -> None:
    """SKE-SK2 Case 2: Decline makes 0 writes; editing constraints issues a fresh proposal/token."""
    connect, events = sk2_env

    async def _elicit_accept(_context, _params):
        return types.ElicitResult(action="accept", content={"approved": True})

    async with connect(_elicit_accept) as client:
        declined = await run_video_to_playlist_workflow(
            client.call_tool_json,
            seed_video="rec_0000000",
            topic="recursion",
            target_duration="PT30M",
            max_item_duration="PT20M",
            approval_decision=lambda _p: "decline",
        )
        assert declined["status"] == "DECLINED"
        assert [e for e in events() if e["method"] in {"create_playlist", "insert_playlist_item"}] == []

        seen_tokens: list[str] = []

        def _edit_then_approve(proposal: dict):
            seen_tokens.append(proposal["confirmation_token"])
            if len(seen_tokens) == 1:
                return ("edit", {"target_duration": "PT40M"})
            return "approve"

        edited = await run_video_to_playlist_workflow(
            client.call_tool_json,
            seed_video="rec_0000000",
            topic="recursion",
            target_duration="PT30M",
            max_item_duration="PT20M",
            approval_decision=_edit_then_approve,
        )

    assert edited["status"] == "COMPLETED", edited
    assert len(seen_tokens) == 2
    assert seen_tokens[0] != seen_tokens[1]
    assert edited["confirm_payload"]["token"] == seen_tokens[1]
    assert edited["analysis"]["total_items"] == 4


async def test_ske_sk2_budget_denial_and_unavailable_seed_halt_with_zero_writes(sk2_env) -> None:
    """SKE-SK2 Case 3: Over-budget and unavailable seed halt cleanly with zero outbound writes."""
    connect, events = sk2_env

    async with connect(units=2) as client:
        over_budget = await run_video_to_playlist_workflow(
            client.call_tool_json,
            seed_video="rec_0000000",
            topic="recursion",
            target_duration="PT30M",
            max_item_duration="PT20M",
            approval_decision=lambda _p: "approve",
        )
        assert over_budget["status"] == "HALTED"
        assert over_budget["writes"] == 0

    async def _elicit_accept(_context, _params):
        return types.ElicitResult(action="accept", content={"approved": True})

    async with connect(_elicit_accept) as client:
        missing_seed = await run_video_to_playlist_workflow(
            client.call_tool_json,
            seed_video="missing1234",
            topic="recursion",
            target_duration="PT30M",
            max_item_duration="PT20M",
            approval_decision=lambda _p: "approve",
        )
        assert missing_seed["status"] == "HALTED"
        assert missing_seed["step"] == "get_video_details"
        assert missing_seed["writes"] == 0

    assert [e for e in events() if e["method"] in {"create_playlist", "insert_playlist_item"}] == []
