"""Enforce the SRS line-coverage targets against a coverage.py JSON report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

TARGETS = {
    "scoring": (("discovery/scoring.py", None),),
    "duration parsing": (("metadata.py", "parse_duration_seconds"),),
    "solver": (("curation/solver.py", None),),
    "quota": (("platform/quota.py", None),),
    "confirmation": (("curation/approval.py", None), ("curation/execution.py", None)),
}


def coverage_gates(report: dict[str, Any]) -> list[tuple[str, int, int, int]]:
    rows = report["files"]
    totals = report["totals"]
    gates = [("overall", totals["covered_lines"], totals["num_statements"], 80)]
    for area, scopes in TARGETS.items():
        covered = statements = 0
        for path, function in scopes:
            suffix = f"focuslist/{path}"
            matches = [
                row for name, row in rows.items()
                if name.replace("\\", "/").endswith(suffix)
            ]
            if len(matches) != 1:
                raise ValueError(f"Missing or ambiguous coverage data for {path}")
            element = matches[0] if function is None else matches[0]["functions"][function]
            covered += element["summary"]["covered_lines"]
            statements += element["summary"]["num_statements"]
        if not statements:
            raise ValueError(f"No measured statements for {area}")
        gates.append((area, covered, statements, 90))
    return gates


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        gates = coverage_gates(json.loads(args.report.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Coverage gate could not read evidence: {exc}\n")
    success = True
    for name, covered, total, threshold in gates:
        passed = total > 0 and 100 * covered >= threshold * total
        percent = 100 * covered / total if total else 0
        print(f"{name}: {covered}/{total} = {percent:.2f}% (≥{threshold}%) "
              f"{'PASS' if passed else 'FAIL'}")
        success &= passed
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
