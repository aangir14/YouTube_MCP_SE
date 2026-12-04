#!/usr/bin/env bash
set -euo pipefail

reports="${1:?Report directory required}"
export FOCUSLIST_PROVIDER=fixture
mkdir -p "$reports"
status=0
python -m build --no-isolation --outdir "$reports/packages" || status=1
python -m ruff check . || status=1
python -m mypy --ignore-missing-imports src/focuslist || status=1
python -m pytest -q --junitxml="$reports/fixture-tests.xml" --cov=focuslist \
  --cov-report=term --cov-report="json:$reports/coverage.json" || status=1
python scripts/check-release-coverage.py "$reports/coverage.json" \
  | tee "$reports/coverage-gates.txt" || status=1
python -m focuslist.platform.compliance | tee "$reports/compliance.txt" || status=1
python scripts/check-submission.py | tee "$reports/submission-artifacts.txt" || status=1
python -m scripts.benchmark_release | tee "$reports/benchmarks.json" || status=1
exit "$status"
