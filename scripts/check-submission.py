"""Check required Submission 2/3 artifacts, local links and distilled ADR citations."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

REQUIRED = (
    "docs/design.md",
    "skills/brain/brain-refine/SKILL.md",
    "skills/brain/brain-query/SKILL.md",
    "skills/local-check/SKILL.md",
    "brain/index.md",
    "brain/log.md",
    "brain/projects/stage-2-review.md",
    "brain/projects/stage-3-review.md",
    "docs/testing.md",
    "skills/video-to-playlist/SKILL.md",
    "docs/defects.md",
    "docs/traceability.md",
)
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def local_targets(path: Path) -> list[Path]:
    """Resolve local Markdown targets, ignoring fenced examples and web URLs."""
    text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    targets = []
    for target in LINK.findall(text):
        target = target.strip().strip("<>").split("#", 1)[0]
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        targets.append((path.parent / unquote(target)).resolve())
    return targets


def check(root: Path) -> list[str]:
    errors = []
    for name in REQUIRED:
        path = root / name
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            errors.append(f"Missing or empty artifact: {name}")
    for level in ("unit", "integration", "system"):
        if not list((root / "tests" / level).glob("test_*.py")):
            errors.append(f"Missing runnable tests: tests/{level}")
    for folder in ("inbox", "projects", "areas", "resources", "archive"):
        if not (root / "brain" / folder).is_dir():
            errors.append(f"Missing PARA folder: brain/{folder}")

    adrs = sorted((root / "docs" / "adr").glob("ADR-*.md"))
    if not adrs:
        errors.append("No architecture decision records found")
    distilled = (root / "brain" / "resources").resolve()
    for adr in adrs:
        if not any(p.is_file() and distilled in p.parents for p in local_targets(adr)):
            errors.append(f"ADR needs an existing distilled resource note: {adr.name}")

    documents = [root / "README.md"]
    for folder in ("docs", "brain", "skills"):
        documents.extend(sorted((root / folder).rglob("*.md")))
    for document in documents:
        for target in local_targets(document):
            if not target.exists():
                errors.append(f"Broken local link in {document.relative_to(root)}: {target}")
    return errors


if __name__ == "__main__":
    repository = Path(__file__).resolve().parents[1]
    findings = check(repository)
    for finding in findings:
        print(finding)
    print(f"Submission 2/3 artifacts, ADR citations and local links: {'FAIL' if findings else 'PASS'}")
    raise SystemExit(bool(findings))
