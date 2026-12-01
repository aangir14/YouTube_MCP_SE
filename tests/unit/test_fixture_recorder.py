"""Unit tests for developer-only sanitized fixture recorder (C13)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from focuslist.errors import InvalidArgumentsError
from focuslist.platform.fixture_provider import FixtureVideoProvider
from focuslist.platform.recorder import record_public_fixtures, scrub_video_to_fixture
from focuslist.types import VideoRecord


def test_record_public_fixtures_writes_sanitized_files(
    tmp_path: Path, fixture_provider: FixtureVideoProvider
) -> None:
    counts = record_public_fixtures(
        fixture_provider, tmp_path, query="recursion", max_videos=5
    )
    assert counts["videos"] >= 1
    assert counts["channels"] >= 1
    assert counts["categories"] >= 1

    videos_data = json.loads((tmp_path / "sample_videos.json").read_text(encoding="utf-8"))
    assert all(item["untrusted"] is True for item in videos_data)
    assert (tmp_path / "sample_channels.json").exists()
    assert (tmp_path / "sample_categories.json").exists()


def test_scrub_video_rejects_raw_authorization_data() -> None:
    bad_video = VideoRecord(
        video_id="bad_auth_01",
        canonical_url="https://www.youtube.com/watch?v=bad_auth_01",
        title="Leak Bearer ya29.secret_token_value",
        channel_id="UC_test_01",
        channel_title="Test",
        duration_seconds=300,
    )
    with pytest.raises(InvalidArgumentsError):
        scrub_video_to_fixture(bad_video)


def test_recorder_cli_exports_from_fixtures_and_rejects_existing_output(tmp_path, monkeypatch):
    from focuslist.cli import app

    repo = Path(__file__).resolve().parents[2]
    working = tmp_path / "working"
    working.mkdir()
    monkeypatch.chdir(working)
    monkeypatch.setenv("FOCUSLIST_FIXTURE_DIR", str(repo / "tests" / "fixtures"))
    monkeypatch.setenv("FOCUSLIST_PROVIDER", "live")
    runner = CliRunner()
    path = tmp_path / "export"
    args = ["record-fixtures", "--output", str(path), "--max-videos", "2"]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert 1 <= json.loads(result.stdout)["videos"] <= 2
    created = (path / "sample_videos.json").read_bytes()
    assert runner.invoke(app, args).exit_code == 2
    assert runner.invoke(app, ["record-fixtures", "--output", str(working / "bad")]).exit_code == 2
    assert (path / "sample_videos.json").read_bytes() == created


def test_recorder_cli_live_preflight_blocks_all_calls_and_export(tmp_path, monkeypatch):
    from focuslist import cli

    provider = FixtureVideoProvider()
    monkeypatch.setattr(cli, "LiveVideoProvider", lambda *args, **kwargs: provider)
    monkeypatch.setenv("FOCUSLIST_REQUEST_UNIT_CAP", "1")
    path = tmp_path / "blocked-export"
    denied = CliRunner().invoke(cli.app, ["record-fixtures", "--output", str(path), "--live"])
    assert denied.exit_code == 1
    assert "QUOTA_BUDGET_EXCEEDED" in denied.output
    assert provider.network_attempts == provider.writes == 0
    assert not path.exists()
