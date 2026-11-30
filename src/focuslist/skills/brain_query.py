"""Implementation of SK-5 brain-query Second Brain Q&A and reviewable spec drafting (C21)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from focuslist.skills.brain_refine import PARA_FOLDERS, _frontmatter_list
from focuslist.skills.validator import parse_yaml_frontmatter

_WORD_RE = re.compile(r"[a-z0-9][a-z0-9_-]*")
_STOP_WORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how",
        "in", "is", "it", "of", "on", "or", "that", "the", "this", "to", "what",
        "when", "where", "which", "who", "why", "with",
    }
)


@dataclass(frozen=True, slots=True)
class NoteCitation:
    """Grounded citation to an indexed Second Brain note."""

    path: str
    title: str
    author: str
    status: str
    srs_ids: list[str]
    sources: list[str]
    evidence: list[str]
    uncertainty: list[str]
    matched_terms: list[str]
    excerpt: str


@dataclass(frozen=True, slots=True)
class BrainQueryResult:
    """Grounded answer or explicit gap report from brain-query (SK-5)."""

    question: str
    supported: bool
    answer: str
    citations: list[NoteCitation] = field(default_factory=list)
    evidence_gaps: list[str] = field(default_factory=list)
    youtube_calls: int = 0
    youtube_writes: int = 0


@dataclass(frozen=True, slots=True)
class SpecDraftResult:
    """Reviewable ADR/SRS draft generated from cited Second Brain notes."""

    target_kind: str  # "adr" | "srs"
    topic: str
    status: str  # "DRAFT_READY" | "NEEDS_EVIDENCE"
    review_required: bool
    draft_markdown: str
    citations: list[NoteCitation] = field(default_factory=list)
    evidence_gaps: list[str] = field(default_factory=list)
    pr_checklist: list[str] = field(default_factory=list)
    written_files: list[str] = field(default_factory=list)
    youtube_calls: int = 0
    youtube_writes: int = 0


def _tokenize(text: str) -> set[str]:
    return {t for t in _WORD_RE.findall(text.lower()) if t not in _STOP_WORDS and len(t) > 1}


def _first_relevant_excerpt(body: str, query_terms: set[str]) -> str:
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if _tokenize(line) & query_terms:
            return line[:220]
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if line and not line.startswith("#"):
            return line[:220]
    return ""


def query_vault(
    vault_root: Path | str,
    question: str,
    *,
    max_citations: int = 5,
) -> BrainQueryResult:
    """Answer a question strictly from Second Brain notes with citations and gap detection."""
    root = Path(vault_root)
    query_terms = _tokenize(question)
    if not query_terms:
        return BrainQueryResult(
            question=question,
            supported=False,
            answer="Cannot evaluate empty or stop-word-only query without Second Brain terms.",
            evidence_gaps=["Query contains no searchable domain terms."],
        )

    scored: list[tuple[int, NoteCitation]] = []
    for folder in PARA_FOLDERS:
        folder_dir = root / folder
        if not folder_dir.is_dir():
            continue
        for md_path in sorted(folder_dir.rglob("*.md")):
            try:
                fm, body = parse_yaml_frontmatter(md_path.read_text(encoding="utf-8"))
            except ValueError:
                continue
            title = str(fm.get("title") or md_path.stem)
            author = str(fm.get("author") or "Unknown")
            status = str(fm.get("status") or "draft")
            srs_ids = _frontmatter_list(fm.get("srs_ids"))
            sources = _frontmatter_list(fm.get("sources"))
            evidence = _frontmatter_list(fm.get("evidence"))
            uncertainty = _frontmatter_list(fm.get("uncertainty"))

            searchable = " ".join([title, " ".join(srs_ids), " ".join(sources), body])
            note_terms = _tokenize(searchable)
            overlap = sorted(query_terms & note_terms)
            if not overlap:
                continue

            # Weight title and SRS matches higher than body-only matches
            title_hits = len(query_terms & _tokenize(title))
            srs_hits = len(query_terms & _tokenize(" ".join(srs_ids)))
            score = len(overlap) + (2 * title_hits) + (2 * srs_hits)
            rel_path = md_path.relative_to(root).as_posix()
            scored.append(
                (
                    score,
                    NoteCitation(
                        path=rel_path,
                        title=title,
                        author=author,
                        status=status,
                        srs_ids=srs_ids,
                        sources=sources,
                        evidence=evidence,
                        uncertainty=uncertainty,
                        matched_terms=overlap[:8],
                        excerpt=_first_relevant_excerpt(body, query_terms),
                    ),
                )
            )

    scored.sort(key=lambda pair: (-pair[0], pair[1].path))
    citations = [item for _, item in scored[:max_citations]]

    if not citations:
        return BrainQueryResult(
            question=question,
            supported=False,
            answer=(
                "Insufficient Second Brain evidence: no indexed note in brain/ matches this query. "
                "Capture and review a supporting note via brain-ingest before making a claim."
            ),
            citations=[],
            evidence_gaps=[
                "No indexed Second Brain note matched the query terms.",
            ],
        )

    gaps: list[str] = []
    for cite in citations:
        if not cite.evidence:
            gaps.append(f"{cite.path}: Missing supporting test/evidence links.")
        if any(u.startswith("MISSING_") for u in cite.uncertainty):
            gaps.append(f"{cite.path}: Contains unresolved MISSING_* uncertainty markers.")
        if cite.status.lower() == "draft":
            gaps.append(f"{cite.path}: Note status is 'draft' and awaits review/promotion.")

    cite_summary = "; ".join(f"{c.title} ([{c.path}]({c.path}))" for c in citations)
    answer_lines = [f"Grounded in {len(citations)} Second Brain note(s): {cite_summary}."]
    for cite in citations:
        srs_label = ", ".join(cite.srs_ids) if cite.srs_ids else "unmapped"
        if cite.excerpt:
            answer_lines.append(f"- [{cite.title}]({cite.path}) (`{srs_label}`): {cite.excerpt}")
        else:
            answer_lines.append(f"- [{cite.title}]({cite.path}) (`{srs_label}`)")

    return BrainQueryResult(
        question=question,
        supported=True,
        answer="\n".join(answer_lines),
        citations=citations,
        evidence_gaps=gaps,
    )


def draft_spec_update(
    vault_root: Path | str,
    *,
    target_kind: str,
    topic: str,
    question: str,
    author: str = "Ayush Patel",
    date: str = "2026-11-30",
) -> SpecDraftResult:
    """Produce a reviewable ADR or SRS draft from cited Second Brain notes without mutating canonical docs."""
    kind = target_kind.strip().lower()
    if kind not in {"adr", "srs"}:
        raise ValueError(f"target_kind must be 'adr' or 'srs' (got {target_kind!r}).")

    q_res = query_vault(vault_root, question)
    all_srs = list(dict.fromkeys(srs for cite in q_res.citations for srs in cite.srs_ids))
    srs_line = ", ".join(all_srs) if all_srs else "TBD (requires requirement mapping)"

    cite_bullets = (
        "\n".join(
            f"- [{c.title}](../brain/{c.path}) (author: {c.author}, status: `{c.status}`, SRS: {', '.join(c.srs_ids) or 'unmapped'})"
            for c in q_res.citations
        )
        if q_res.citations
        else "- *(No supporting Second Brain notes found — see Evidence Gaps below)*"
    )
    gap_bullets = (
        "\n".join(f"- {g}" for g in q_res.evidence_gaps)
        if q_res.evidence_gaps
        else "- None identified in cited notes."
    )

    heading = f"# Draft {kind.upper()} Update: {topic}"
    draft_md = (
        f"{heading}\n\n"
        f"- **Author:** {author}\n"
        f"- **Date:** {date}\n"
        f"- **Status:** Proposed (Requires Team PR Review)\n"
        f"- **SRS IDs:** {srs_line}\n\n"
        f"## Grounded Context\n\n{q_res.answer}\n\n"
        f"## Cited Second Brain Notes\n\n{cite_bullets}\n\n"
        f"## Evidence Gaps & Open Questions\n\n{gap_bullets}\n"
    )

    return SpecDraftResult(
        target_kind=kind,
        topic=topic,
        status="DRAFT_READY" if q_res.supported else "NEEDS_EVIDENCE",
        review_required=True,
        draft_markdown=draft_md,
        citations=q_res.citations,
        evidence_gaps=q_res.evidence_gaps,
        pr_checklist=[
            "Open a pull request rather than editing canonical SRS/ADR documents directly.",
            "Verify every cited Second Brain note path and SRS ID.",
            "Obtain teammate review (both teammates required for FR-7/FR-9 changes).",
        ],
        written_files=[],
    )
