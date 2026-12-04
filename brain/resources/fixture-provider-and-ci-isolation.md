---
title: "Testing without a real account"
author: "Aangir Doshi"
date: 2026-11-19
type: research-note
status: active
srs_ids:
  - "FR-11.1"
  - "FR-11.2"
  - "FR-11.3"
  - "TQ-1"
  - "TQ-2"
  - "TQ-3"
  - "TQ-4"
  - "TQ-5"
  - "TQ-6"
  - "NFR-SEC"
  - "COM-5"
  - "COM-6"
sources:
  - "FocusList_SRS_Condensed.docx Section 4.11, 6.6, TQ-1 to TQ-6"
  - "brain/log.md#project-delivery"
  - "Project_1_YouTube_MCP.pdf (Testing & Security Constraints)"
evidence:
  - "docs/testing/acceptance-cases.md#ci-fixture"
  - "docs/testing/acceptance-cases.md#ci-live"
  - "docs/testing/acceptance-cases.md#it-provider"
  - "docs/testing/acceptance-cases.md#neg-upstream"
uncertainty:
  - "Sample responses cannot represent every live API or network failure."
updated: "2026-12-04"
---

# Testing without a real account

Daily tests should not depend on a changing YouTube result, spend API allowance
or need account secrets. We use made-up video and channel records in
`tests/fixtures/`. A fixture is simply saved sample data used by a test.

`FixtureVideoProvider` reads these files through the same interface as the real
provider. It counts requests and playlist changes so tests can check exactly what
happened. `FaultInjectionProvider` adds controlled failures such as a timeout,
expired permission, exhausted allowance or a missing YouTube channel.

## Checks that matter

- The same sample data gives the same results.
- Invalid or over-budget requests make no provider calls.
- No playlist changes happen before approval.
- A temporary failure retries only when permitted and within the allowance.
- The MCP server starts, answers a request and stops cleanly.
- Test files and reports contain no real account data or secrets.

[Pull-request checks](../../.github/workflows/pr-fixture-ci.yml) force sample-data
mode and block external networking during tests. Local test connections are
allowed. The [separate scheduled check](../../.github/workflows/scheduled-youtube-smoke.yml)
requires an approved account and limits each run to 500 units and five searches.
The checked GitHub history contains no scheduled live execution.

Mocks cannot reproduce every Google response or connection failure. Keep tests
for missing fields, multiple pages and error handling, and report real-account
observations separately.

[SRS](../../FocusList_SRS_Condensed.docx) ·
[Provider tests](../../tests/integration/test_provider_boundary.py) ·
[Server tests](../../tests/system/test_mcp_stdio_harness.py) ·
[delivery record](../log.md#project-delivery)
