"""Implementation of SK-3 brain-ingest Second Brain capture and indexing (C20)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from focuslist.platform.auth import redact_secrets
from focuslist.skills.brain_refine import (
    PARA_FOLDERS,
    _format_frontmatter,
    _frontmatter_list,
    validate_vault,
)
from focuslist.skills.validator import parse_yaml_frontmatter

_SLUG_RE = re.compile(r"[^a-z0-9]+")


@dataclass(frozen=True, slots=True)
class IngestSource:
    """Structured input record for SK-3 brain-ingest."""

    title: str
    sources: list[str]
    author: str
    date: str
    note_type: str = "research-note"
    status: str = "draft"
    srs_ids: list[str] = field(default_factory=list)
    summary: str = ""
    evidence: list[str] = field(default_factory=list)
    uncertainty: list[str] = field(default_factory=list)
    filename: str | None = None


@dataclass(frozen=True, slots=True)
class BrainIngestReport:
    """Outcome summary of running brain-ingest against a Second Brain vault."""

    status: str  # "INGESTED" | "DUPLICATE" | "REJECTED"
    note_path: str | None = None
    duplicate_of: str | None = None
    missing_fields: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    validation_errors: list[str] = field(default_factory=list)
    valid: bool = True
    youtube_calls: int = 0
    youtube_writes: int = 0


def _slugify(title: str) -> str:
    slug = _SLUG_RE.sub("-", title.lower()).strip("-")
    return slug[:80] or "ingested-note"


def _find_duplicate(
    vault_root: Path,
    *,
    title: str,
    sources: list[str],
    target_rel: str,
) -> str | None:
    norm_title = title.strip().casefold()
    norm_sources = {s.strip().casefold() for s in sources if s.strip()}

    for folder in PARA_FOLDERS:
        folder_dir = vault_root / folder
        if not folder_dir.is_dir():
            continue
        for md_path in sorted(folder_dir.rglob("*.md")):
            rel = md_path.relative_to(vault_root).as_posix()
            if rel == target_rel:
                return rel
            try:
                fm, _ = parse_yaml_frontmatter(md_path.read_text(encoding="utf-8"))
            except ValueError:
                continue
            existing_title = str(fm.get("title") or "").strip().casefold()
            if norm_title and existing_title == norm_title:
                return rel
            existing_sources = {s.strip().casefold() for s in _frontmatter_list(fm.get("sources"))}
            if norm_sources and (norm_sources & existing_sources):
                return rel
    return None


def _append_index_row(index_path: Path, row: str) -> None:
    if not index_path.is_file():
        return
    text = index_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # Insert right after the last table row in section 1 if a markdown table exists
    insert_at: int | None = None
    in_catalog_table = False
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(("| Note Title |", "| Title |")):
            in_catalog_table = True
            insert_at = idx + 1
        elif in_catalog_table:
            if stripped.startswith("|"):
                insert_at = idx + 1
            elif stripped == "":
                break
            else:
                break

    if insert_at is not None:
        lines.insert(insert_at, row)
        index_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    else:
        suffix = "" if text.endswith("\n") else "\n"
        index_path.write_text(text + suffix + row + "\n", encoding="utf-8")


def _append_log_entry(log_path: Path, entry: str) -> None:
    if not log_path.is_file():
        return
    existing = log_path.read_text(encoding="utf-8").rstrip()
    log_path.write_text(existing + "\n\n" + entry.strip() + "\n", encoding="utf-8")


def ingest_source(vault_root: Path | str, record: IngestSource) -> BrainIngestReport:
    """Ingest a supplied source into brain/inbox/, updating index.md and log.md safely."""
    root = Path(vault_root)
    clean_title = record.title.strip()
    clean_sources = [s.strip() for s in record.sources if s.strip()]
    clean_author = record.author.strip()
    clean_date = record.date.strip()

    missing_required: list[str] = []
    if not clean_title:
        missing_required.append("title")
    if not clean_sources:
        missing_required.append("sources")
    if not clean_author:
        missing_required.append("author")
    if not clean_date:
        missing_required.append("date")

    if missing_required:
        return BrainIngestReport(
            status="REJECTED",
            missing_fields=missing_required,
            warnings=[f"Rejected ingest: missing required field(s): {', '.join(missing_required)}."],
            valid=False,
        )

    raw_check = "\n".join(
        [clean_title, clean_author, record.summary, *clean_sources, *record.evidence, *record.uncertainty]
    )
    if redact_secrets(raw_check) != raw_check:
        return BrainIngestReport(
            status="REJECTED",
            warnings=["Rejected ingest: potential secret or token pattern detected in input."],
            valid=False,
        )

    slug = record.filename.strip() if record.filename else f"{_slugify(clean_title)}.md"
    if not slug.endswith(".md"):
        slug = f"{slug}.md"
    target_rel = f"inbox/{slug}"

    dup = _find_duplicate(
        root,
        title=clean_title,
        sources=clean_sources,
        target_rel=target_rel,
    )
    if dup is not None:
        return BrainIngestReport(
            status="DUPLICATE",
            duplicate_of=dup,
            warnings=[f"Duplicate source/title detected; preserved existing note '{dup}'."],
            valid=True,
        )

    missing_optional: list[str] = []
    warnings: list[str] = []
    srs_ids = [s.strip() for s in record.srs_ids if s.strip()]
    evidence = [e.strip() for e in record.evidence if e.strip()]
    uncertainty = [u.strip() for u in record.uncertainty if u.strip()]
    summary = record.summary.strip()

    if not srs_ids:
        missing_optional.append("srs_ids")
        uncertainty.append("MISSING_SRS_IDS: Requirement mapping not supplied; verify before promotion.")
    if not evidence:
        missing_optional.append("evidence")
        uncertainty.append("MISSING_EVIDENCE: No supporting test or log evidence supplied.")
    if not summary:
        missing_optional.append("summary")
        summary = "Summary not supplied; review raw source before promoting from inbox."
        uncertainty.append("MISSING_SUMMARY: Evidence summary omitted in capture.")
    if not record.uncertainty:
        uncertainty.append("No explicit uncertainty supplied at capture; verify assumptions.")

    if missing_optional:
        warnings.append(
            f"Captured with explicit missing-claim markers for: {', '.join(missing_optional)}."
        )

    fm: dict[str, object] = {
        "title": clean_title,
        "author": clean_author,
        "date": clean_date,
        "type": record.note_type.strip() or "research-note",
        "status": record.status.strip() or "draft",
        "srs_ids": srs_ids,
        "sources": clean_sources,
        "evidence": evidence,
        "uncertainty": uncertainty,
    }

    srs_display = ", ".join(srs_ids) if srs_ids else "*(unmapped)*"
    sources_md = "\n".join(f"- `{s}`" for s in clean_sources)
    evidence_md = "\n".join(f"- `{e}`" for e in evidence) if evidence else "- *(none supplied — marked in uncertainty)*"
    uncertainty_md = "\n".join(f"- {u}" for u in uncertainty)

    body = (
        f"# {clean_title}\n\n"
        f"## Evidence Summary\n\n{summary}\n\n"
        f"## Sources & Traceability\n\n"
        f"- **SRS IDs:** {srs_display}\n"
        f"{sources_md}\n\n"
        f"## Supporting Evidence\n\n{evidence_md}\n\n"
        f"## Uncertainty & Open Questions\n\n{uncertainty_md}\n"
    )

    inbox_dir = root / "inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)
    note_file = root / target_rel
    note_file.write_text(_format_frontmatter(fm) + "\n\n" + body, encoding="utf-8")

    ev_cell = ", ".join(f"`{e}`" for e in evidence) if evidence else "*(pending)*"
    index_row = (
        f"| **{clean_title}** | [`{target_rel}`]({target_rel}) | {clean_author} | "
        f"{clean_date} | {fm['type']} | {fm['status']} | {srs_display} | {ev_cell} |"
    )
    _append_index_row(root / "index.md", index_row)

    log_entry = (
        f"### brain-ingest Capture ({clean_date})\n\n"
        f"- **Note:** [{clean_title}]({target_rel}) (`{fm['status']}`, `{fm['type']}`)\n"
        f"- **Author:** {clean_author} · **SRS IDs:** {srs_display}\n"
        f"- **Sources:** {', '.join(clean_sources)}\n"
        f"- **Uncertainty / Missing Fields:** {len(uncertainty)} item(s) recorded"
    )
    _append_log_entry(root / "log.md", log_entry)

    val_errors = validate_vault(root)
    return BrainIngestReport(
        status="INGESTED",
        note_path=target_rel,
        missing_fields=missing_optional,
        warnings=warnings,
        validation_errors=val_errors,
        valid=len(val_errors) == 0,
    )
