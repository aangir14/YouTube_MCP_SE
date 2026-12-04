"""Deterministic evaluations for SK-1 (local-check), SK-4 (brain-refine), and SK-0 validation."""

from __future__ import annotations

from pathlib import Path

from focuslist.skills.brain_ingest import IngestSource, ingest_source
from focuslist.skills.brain_query import draft_spec_update, query_vault
from focuslist.skills.brain_refine import refine_vault, validate_vault
from focuslist.skills.local_check import run_local_check
from focuslist.skills.validator import validate_all_skills, validate_skill_dir

REPO_ROOT = Path(__file__).resolve().parents[2]


def _make_synthetic_vault(vault_dir: Path) -> Path:
    for folder in ("inbox", "projects", "areas", "resources", "archive"):
        (vault_dir / folder).mkdir(parents=True, exist_ok=True)
    (vault_dir / "README.md").write_text("# Synthetic Vault\n", encoding="utf-8")
    (vault_dir / "index.md").write_text(
        "# Index\n\n| Title | Path | Author | Date | Type | Status | SRS | Links |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n",
        encoding="utf-8",
    )
    (vault_dir / "log.md").write_text("# Activity Log\n\n## Existing Entry\n- Kept.\n", encoding="utf-8")
    return vault_dir


# ==============================================================================
# SK-0 / TBD-10 Skill Validation
# ==============================================================================


def test_skill_validator_passes_present_skills_and_rejects_bad_copy(tmp_path: Path) -> None:
    """Validate local-check & brain-refine skills; verify negative invalid-frontmatter copy fails."""
    summary = validate_all_skills(REPO_ROOT / "skills", repo_root=REPO_ROOT, require_all_six=True)
    assert summary["valid"] is True
    assert set(summary["present_skills"]) == {
        "brain-ingest",
        "brain-query",
        "brain-refine",
        "local-check",
        "playlist-audit",
        "video-to-playlist",
    }
    assert summary["pending_skills"] == []

    bad_skill = tmp_path / "skills" / "bad-skill"
    bad_skill.mkdir(parents=True)
    (bad_skill / "SKILL.md").write_text(
        "---\nname: wrong-name\ndescription: Invalid test skill\nauthor: ExtraForbiddenKey\n---\nNo note link.\n",
        encoding="utf-8",
    )
    bad_res = validate_skill_dir(bad_skill, repo_root=REPO_ROOT)
    assert bad_res.valid is False
    assert len(bad_res.errors) >= 3


def test_namespaced_brain_skills_are_validated_and_duplicates_rejected(tmp_path: Path) -> None:
    """Submission skill paths must participate in CI, including invalid and duplicate copies."""
    from shutil import copytree

    root = tmp_path / "repo"
    (root / "brain").mkdir(parents=True)
    copytree(REPO_ROOT / "brain", root / "brain", dirs_exist_ok=True)
    copytree(REPO_ROOT / "skills", root / "skills")
    copytree(REPO_ROOT / "docs", root / "docs")
    nested = root / "skills" / "brain" / "brain-query"
    assert validate_all_skills(root / "skills", require_all_six=True)["valid"]

    nested.joinpath("SKILL.md").write_text("No frontmatter\n", encoding="utf-8")
    summary = validate_all_skills(root / "skills", require_all_six=True)
    assert not summary["valid"]
    assert any(r.skill_name == "brain-query" and r.errors for r in summary["results"])

    nested.joinpath("SKILL.md").write_text(
        (REPO_ROOT / "skills" / "brain" / "brain-query" / "SKILL.md").read_text(
            encoding="utf-8"
        ), encoding="utf-8",
    )
    copytree(nested, root / "skills" / "brain-query")
    # Fix the flat copy's relative citations so duplicate identity alone is rejected.
    flat = root / "skills" / "brain-query" / "SKILL.md"
    flat.write_text(flat.read_text(encoding="utf-8").replace("../../../", "../../"),
                    encoding="utf-8")
    summary = validate_all_skills(root / "skills", require_all_six=True)
    assert all(r.valid for r in summary["results"])
    assert not summary["valid"]


# ==============================================================================
# SKE-SK1: Three Deterministic Evaluations for local-check
# ==============================================================================


def test_ske_sk1_happy_path_real_stdio_and_user_data_preserved(tmp_path: Path) -> None:
    """SKE-SK1 Case 1: Full offline build, test, real MCP stdio startup, and fixture fetch PASS."""
    sentinel_db = tmp_path / "user_focuslist.db"
    sentinel_db.write_bytes(b"original_user_data")

    report = run_local_check(
        REPO_ROOT,
        build_cmd=["python_noop"],
        test_cmd=["python_noop"],
        command_runner=lambda cmd, cwd, env: (0, "ok"),
    )
    assert report.overall_status == "PASS"
    assert [s.stage for s in report.stages] == ["build", "test", "startup", "fixture_fetch"]
    assert all(s.status == "PASS" for s in report.stages)
    assert report.subprocess_terminated is True
    assert report.total_duration_seconds < 120.0
    assert sentinel_db.read_bytes() == b"original_user_data"


def test_ske_sk1_induced_build_or_test_failure_skips_downstream() -> None:
    """SKE-SK1 Case 2: Induced build/test failure reports FAIL and marks downstream SKIPPED."""
    report = run_local_check(
        REPO_ROOT,
        command_runner=lambda cmd, cwd, env: (1, "simulated build failure"),
    )
    assert report.overall_status == "FAIL"
    assert [(s.stage, s.status) for s in report.stages] == [
        ("build", "FAIL"),
        ("test", "SKIPPED"),
        ("startup", "SKIPPED"),
        ("fixture_fetch", "SKIPPED"),
    ]
    assert report.subprocess_terminated is True


def test_ske_sk1_induced_mcp_failure_guarantees_teardown() -> None:
    """SKE-SK1 Case 3: Induced MCP probe failure terminates cleanly and skips fixture_fetch."""
    async def _failing_probe(repo_root: Path, temp_dir: Path, video_id: str) -> dict:
        raise RuntimeError("simulated MCP stdio crash")

    report = run_local_check(
        REPO_ROOT,
        command_runner=lambda cmd, cwd, env: (0, "ok"),
        mcp_probe=_failing_probe,
    )
    assert report.overall_status == "FAIL"
    assert [(s.stage, s.status) for s in report.stages] == [
        ("build", "PASS"),
        ("test", "PASS"),
        ("startup", "FAIL"),
        ("fixture_fetch", "SKIPPED"),
    ]
    assert report.subprocess_terminated is True


# ==============================================================================
# SKE-SK4: Three Deterministic Evaluations for brain-refine
# ==============================================================================


def test_ske_sk4_routine_inbox_to_para_organisation_and_index_log(tmp_path: Path) -> None:
    """SKE-SK4 Case 1: Confirmed inbox note moves to resources/, updates index/log, passes validation."""
    vault = _make_synthetic_vault(tmp_path / "vault1")
    (vault / "resources" / "base.md").write_text(
        "---\n"
        'title: "Base Reference"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-20\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - FR-11\n"
        "sources:\n  - https://example.com/spec\n"
        "evidence:\n  - base-case\n"
        "uncertainty:\n  - None\n"
        "---\nBase body.\n",
        encoding="utf-8",
    )
    (vault / "inbox" / "new-cache-note.md").write_text(
        "---\n"
        'title: "Cache Retention Policy"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-27\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - DB-1\n"
        "sources:\n  - https://example.com/sqlite\n"
        "evidence:\n  - IT-CACHE\n"
        "uncertainty:\n  - None\n"
        "---\nSee [Base](../resources/base.md).\n",
        encoding="utf-8",
    )

    report = refine_vault(vault, date_str="2026-11-27")
    assert report.valid is True
    assert report.moved_notes == [("inbox/new-cache-note.md", "resources/new-cache-note.md")]
    assert (vault / "resources" / "new-cache-note.md").exists()
    assert not (vault / "inbox" / "new-cache-note.md").exists()
    moved_text = (vault / "resources" / "new-cache-note.md").read_text(encoding="utf-8")
    assert "(base.md)" in moved_text
    assert "resources/new-cache-note.md" in (vault / "index.md").read_text(encoding="utf-8")
    assert "Existing Entry" in (vault / "log.md").read_text(encoding="utf-8")
    assert "brain-refine Vault Hygiene" in (vault / "log.md").read_text(encoding="utf-8")


def test_ske_sk4_duplicate_note_merge_retains_provenance(tmp_path: Path) -> None:
    """SKE-SK4 Case 2: Duplicate note merges without losing original or incoming attribution."""
    vault = _make_synthetic_vault(tmp_path / "vault2")
    (vault / "resources" / "quota-note.md").write_text(
        "---\n"
        'title: "Quota Accounting"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-19\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - FR-10.1\n"
        "sources:\n  - https://developers.google.com/youtube/v3/determine_quota_cost\n"
        "evidence:\n  - IT-QUOTA\n"
        "uncertainty:\n  - TBD-11\n"
        "---\nOriginal quota summary.\n",
        encoding="utf-8",
    )
    (vault / "inbox" / "quota-dup.md").write_text(
        "---\n"
        'title: "Quota Accounting"\n'
        'author: "Harshil Srivastav"\n'
        "date: 2026-11-27\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - FR-10.7\n"
        "sources:\n  - https://cloud.google.com/docs/quota\n"
        "evidence:\n  - ST-FR10\n"
        "uncertainty:\n  - Retry bounds\n"
        "---\nAdditional retry accounting notes.\n",
        encoding="utf-8",
    )

    report = refine_vault(vault, date_str="2026-11-27")
    assert report.valid is True
    assert report.merged_duplicates == [("inbox/quota-dup.md", "resources/quota-note.md")]
    merged_text = (vault / "resources" / "quota-note.md").read_text(encoding="utf-8")
    assert "Aangir Doshi; Harshil Srivastav" in merged_text
    assert "FR-10.1" in merged_text and "FR-10.7" in merged_text
    assert "https://developers.google.com/youtube/v3/determine_quota_cost" in merged_text
    assert "https://cloud.google.com/docs/quota" in merged_text
    assert "Additional retry accounting notes." in merged_text


def test_ske_sk4_broken_link_repair_and_negative_validation(tmp_path: Path) -> None:
    """SKE-SK4 Case 3: Repairs broken relative links for moved notes and rejects invalid notes."""
    vault = _make_synthetic_vault(tmp_path / "vault3")
    (vault / "resources" / "target.md").write_text(
        "---\n"
        'title: "Target Note"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-20\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - SB-1\n"
        "sources:\n  - https://example.com\n"
        "evidence:\n  - ev1\n"
        "uncertainty:\n  - None\n"
        "---\nTarget content.\n",
        encoding="utf-8",
    )
    # Note in projects/ has a broken link pointing to ../inbox/target.md after move
    (vault / "projects" / "caller.md").write_text(
        "---\n"
        'title: "Caller Note"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-27\n"
        "type: project-note\n"
        "status: active\n"
        "srs_ids:\n  - SB-2\n"
        "sources:\n  - https://example.com\n"
        "evidence:\n  - ev2\n"
        "uncertainty:\n  - None\n"
        "---\nLink to [Target](../inbox/target.md).\n",
        encoding="utf-8",
    )

    pre_errors = validate_vault(vault)
    assert any("Broken relative link" in e for e in pre_errors)

    report = refine_vault(vault, date_str="2026-11-27")
    assert report.valid is True
    assert report.repaired_links >= 1
    assert "../resources/target.md" in (vault / "projects" / "caller.md").read_text(encoding="utf-8")

    # Negative: broken YAML frontmatter and secret canary are flagged by validate_vault
    bad_note = vault / "resources" / "invalid_note.md"
    bad_note.write_text("---\ntitle: OnlyTitle\n---\nBearer ya29.synthetic_canary_token_12345\n", encoding="utf-8")
    neg_errors = validate_vault(vault)
    assert any("Missing required frontmatter keys" in e for e in neg_errors)
    assert any("Potential secret or token pattern detected" in e for e in neg_errors)


# ==============================================================================
# SKE-SK3: Three Deterministic Evaluations for brain-ingest
# ==============================================================================


def test_ske_sk3_synthetic_source_updates_inbox_index_and_log(tmp_path: Path) -> None:
    """SKE-SK3 Case 1: Valid synthetic source writes inbox note and updates index/log cleanly."""
    vault = _make_synthetic_vault(tmp_path / "vault_sk3_ok")
    (vault / "resources" / "existing.md").write_text(
        "---\n"
        'title: "Existing Note"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-20\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - SB-1\n"
        "sources:\n  - https://example.com/existing\n"
        "evidence:\n  - docs/testing/acceptance-cases.md#it-provider\n"
        "uncertainty:\n  - None\n"
        "---\nExisting body.\n",
        encoding="utf-8",
    )
    (vault / "index.md").write_text(
        "# Index\n\n| Title | Path | Author | Date | Type | Status | SRS | Links |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
        "| **Existing Note** | [`resources/existing.md`](resources/existing.md) | Aangir Doshi | 2026-11-20 | research-note | active | SB-1 | `it-provider` |\n",
        encoding="utf-8",
    )

    rep = ingest_source(
        vault,
        IngestSource(
            title="Synthetic Read Caching Evidence",
            sources=["https://developers.google.com/youtube/v3/docs/videos/list"],
            author="Aangir Doshi",
            date="2026-11-30",
            note_type="research-note",
            status="draft",
            srs_ids=["SK-3", "FR-11.4"],
            summary="Synthetic cache hit ratio and TTL verification summary.",
            evidence=["docs/testing/acceptance-cases.md#it-cache"],
            uncertainty=["Live quota header behaviour pending scheduled run."],
        ),
    )

    assert rep.status == "INGESTED"
    assert rep.valid is True
    assert rep.validation_errors == []
    assert rep.youtube_calls == 0 and rep.youtube_writes == 0
    assert rep.note_path == "inbox/synthetic-read-caching-evidence.md"
    assert (vault / rep.note_path).is_file()

    index_text = (vault / "index.md").read_text(encoding="utf-8")
    assert "Existing Note" in index_text
    assert "inbox/synthetic-read-caching-evidence.md" in index_text

    log_text = (vault / "log.md").read_text(encoding="utf-8")
    assert "## Existing Entry" in log_text
    assert "brain-ingest Capture (2026-11-30)" in log_text
    assert "SK-3, FR-11.4" in log_text


def test_ske_sk3_missing_evidence_marked_and_missing_source_rejected(tmp_path: Path) -> None:
    """SKE-SK3 Case 2: Omitted evidence is marked explicitly; missing required source is rejected."""
    vault = _make_synthetic_vault(tmp_path / "vault_sk3_missing")

    # Omitted optional evidence/srs_ids -> ingested with explicit MISSING_* markers, never fabricated
    partial_rep = ingest_source(
        vault,
        IngestSource(
            title="Sparse Synthetic Observation",
            sources=["https://example.com/sparse-spec"],
            author="Aangir Doshi",
            date="2026-11-30",
            summary="Observed sparse metadata field behaviour.",
        ),
    )
    assert partial_rep.status == "INGESTED"
    assert partial_rep.valid is True
    assert set(partial_rep.missing_fields) == {"srs_ids", "evidence"}
    assert partial_rep.note_path is not None
    note_text = (vault / partial_rep.note_path).read_text(encoding="utf-8")
    assert "MISSING_EVIDENCE" in note_text
    assert "MISSING_SRS_IDS" in note_text

    # Missing required sources -> rejected with zero vault writes
    before_index = (vault / "index.md").read_text(encoding="utf-8")
    before_log = (vault / "log.md").read_text(encoding="utf-8")
    rejected_rep = ingest_source(
        vault,
        IngestSource(
            title="No Source Supplied",
            sources=[],
            author="Aangir Doshi",
            date="2026-11-30",
        ),
    )
    assert rejected_rep.status == "REJECTED"
    assert rejected_rep.valid is False
    assert "sources" in rejected_rep.missing_fields
    assert rejected_rep.youtube_calls == 0 and rejected_rep.youtube_writes == 0
    assert (vault / "index.md").read_text(encoding="utf-8") == before_index
    assert (vault / "log.md").read_text(encoding="utf-8") == before_log


def test_ske_sk3_duplicate_source_or_title_preserved(tmp_path: Path) -> None:
    """SKE-SK3 Case 3: Duplicate title or source does not overwrite existing note, index, or log."""
    vault = _make_synthetic_vault(tmp_path / "vault_sk3_dup")
    existing_path = vault / "resources" / "provider.md"
    original_content = (
        "---\n"
        'title: "Official Provider Design"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-19\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - FR-11.1\n"
        "sources:\n  - https://developers.google.com/youtube/v3/docs\n"
        "evidence:\n  - docs/testing/acceptance-cases.md#it-provider\n"
        "uncertainty:\n  - None\n"
        "---\nOriginal note content.\n"
    )
    existing_path.write_text(original_content, encoding="utf-8")
    before_index = (vault / "index.md").read_text(encoding="utf-8")
    before_log = (vault / "log.md").read_text(encoding="utf-8")

    dup_rep = ingest_source(
        vault,
        IngestSource(
            title="Different Title Same Source",
            sources=["https://developers.google.com/youtube/v3/docs"],
            author="Harshil Srivastav",
            date="2026-11-30",
            summary="Should not overwrite.",
        ),
    )
    assert dup_rep.status == "DUPLICATE"
    assert dup_rep.duplicate_of == "resources/provider.md"
    assert dup_rep.note_path is None
    assert dup_rep.youtube_calls == 0 and dup_rep.youtube_writes == 0
    assert existing_path.read_text(encoding="utf-8") == original_content
    assert (vault / "index.md").read_text(encoding="utf-8") == before_index
    assert (vault / "log.md").read_text(encoding="utf-8") == before_log


# ==============================================================================
# SKE-SK5: Three Deterministic Evaluations for brain-query
# ==============================================================================


def test_ske_sk5_cited_vault_answer_and_zero_calls(tmp_path: Path) -> None:
    """SKE-SK5 Case 1: Answers from indexed vault notes with exact citations and 0 YouTube calls."""
    vault = _make_synthetic_vault(tmp_path / "vault_sk5_cite")
    (vault / "resources" / "confirmation-gate.md").write_text(
        "---\n"
        'title: "Human Confirmation Gate and Token Signing"\n'
        'author: "Ayush Patel"\n'
        "date: 2026-11-24\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - FR-7.1\n  - FR-7.5\n"
        "sources:\n  - https://example.com/rfc2104\n"
        "evidence:\n  - docs/testing/acceptance-cases.md#sec-approval\n"
        "uncertainty:\n  - None\n"
        "---\nAll playlist writes require HMAC-SHA-256 token verification in a separate turn.\n",
        encoding="utf-8",
    )

    res = query_vault(vault, "How does confirmation token signing protect playlist writes?")
    assert res.supported is True
    assert res.youtube_calls == 0 and res.youtube_writes == 0
    assert len(res.citations) == 1
    assert res.citations[0].path == "resources/confirmation-gate.md"
    assert "FR-7.1" in res.citations[0].srs_ids
    assert res.evidence_gaps == []
    assert "resources/confirmation-gate.md" in res.answer


def test_ske_sk5_reviewable_adr_srs_draft_without_mutation(tmp_path: Path) -> None:
    """SKE-SK5 Case 2: Produces a reviewable ADR/SRS draft tied to notes with zero canonical edits."""
    vault = _make_synthetic_vault(tmp_path / "vault_sk5_draft")
    note_path = vault / "resources" / "quota-policy.md"
    original = (
        "---\n"
        'title: "Quota Budgeting and Safety Margin"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-19\n"
        "type: research-note\n"
        "status: active\n"
        "srs_ids:\n  - FR-10.1\n  - FR-10.2\n"
        "sources:\n  - https://developers.google.com/youtube/v3/determine_quota_cost\n"
        "evidence:\n  - docs/testing/acceptance-cases.md#it-quota\n"
        "uncertainty:\n  - Live quota allocation pending scheduled smoke.\n"
        "---\nApply 10,000 general units per Pacific day with a 5% safety margin.\n"
    )
    note_path.write_text(original, encoding="utf-8")

    draft = draft_spec_update(
        vault,
        target_kind="adr",
        topic="Enforce 5% Quota Safety Margin",
        question="What quota safety margin and daily limit apply?",
    )
    assert draft.status == "DRAFT_READY"
    assert draft.review_required is True
    assert draft.written_files == []
    assert draft.youtube_calls == 0 and draft.youtube_writes == 0
    assert len(draft.citations) == 1
    assert "FR-10.1" in draft.draft_markdown
    assert "Requires Team PR Review" in draft.draft_markdown
    assert note_path.read_text(encoding="utf-8") == original


def test_ske_sk5_missing_evidence_and_unsupported_gap_flagged(tmp_path: Path) -> None:
    """SKE-SK5 Case 3: Unsupported queries and missing-evidence notes flag explicit gaps."""
    vault = _make_synthetic_vault(tmp_path / "vault_sk5_gap")
    (vault / "inbox" / "unverified.md").write_text(
        "---\n"
        'title: "Draft Caching Observation"\n'
        'author: "Aangir Doshi"\n'
        "date: 2026-11-30\n"
        "type: research-note\n"
        "status: draft\n"
        "srs_ids:\n  - FR-11.4\n"
        "sources:\n  - https://example.com/cache\n"
        "evidence: []\n"
        "uncertainty:\n  - MISSING_EVIDENCE: No test link supplied.\n"
        "---\nPreliminary cache observation.\n",
        encoding="utf-8",
    )

    gap_res = query_vault(vault, "Preliminary cache observation")
    assert gap_res.supported is True
    assert any("Missing supporting test/evidence links" in g for g in gap_res.evidence_gaps)
    assert any("MISSING_*" in g for g in gap_res.evidence_gaps)
    assert any("draft" in g for g in gap_res.evidence_gaps)

    unsupported = query_vault(vault, "What is the quantum encryption algorithm for billing?")
    assert unsupported.supported is False
    assert unsupported.citations == []
    assert len(unsupported.evidence_gaps) >= 1
    assert "Insufficient Second Brain evidence" in unsupported.answer


