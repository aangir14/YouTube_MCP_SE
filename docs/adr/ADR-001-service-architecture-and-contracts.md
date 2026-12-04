# ADR-001 Python MCP service

**Recorded:** 23 November 2026 · **Owner:** Aangir Doshi · **Status:** Implemented

**Requirements:** UI, COM, FR-11, DB, portability.

## Decision

Use Python 3.11 or later, the MCP Python SDK's FastMCP server, Pydantic data models
and a Typer command line. The AI client starts FocusList as a local process.
MCP messages use standard input/output; diagnostics use stderr.

Feature code handles discovery and playlists. `VideoProvider` separates it from
Google API access, which stays in `platform/`. SQLite holds local application
state. An injectable clock makes expiry and quota tests repeatable.

## Reason and result

This structure keeps scoring and selection independent of network code and lets
real and sample providers share the same workflows. Shared results contain
`result` and `meta`; errors contain a code, message, recovery hint and retry flag.
The [generated reference](../reference/mcp-reference.md) gives exact schemas.

[Research: provider design](../../brain/resources/official-api-provider-design.md) ·
[Research: offline tests](../../brain/resources/fixture-provider-and-ci-isolation.md) ·
[Server tests](../../tests/system/test_mcp_stdio_harness.py) ·
[Design](../design.md)
