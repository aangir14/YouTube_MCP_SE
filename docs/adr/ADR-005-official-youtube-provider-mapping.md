# ADR-005 Official YouTube provider

**Recorded:** 25 November 2026 · **Owner:** Aangir Doshi · **Status:** Implemented

**Requirements:** FR-1–FR-4, FR-11, FR-12, COM, TQ-2.

## Decision

Use the official Google client only inside `platform/`. The live provider maps
YouTube video, channel, search, playlist, subscription and category responses into
shared project records. Other modules use `VideoProvider` rather than importing
Google clients.

Batch video/channel details and limit pages and candidates. Preserve unavailable
playlist entries and missing fields. Convert API failures into safe project errors,
without returning raw responses that could contain private details.

Sample and failure providers follow the same interface. Mock Google services test
the live adapter without network access or real credentials. Fixture recording
exports only allowed public fields and rejects unsafe credential data.

[Research: API access](../../brain/resources/official-api-provider-design.md) ·
[Mock API tests](../../tests/integration/test_live_provider_mock.py) ·
[Recording tests](../../tests/unit/test_fixture_recorder.py) ·
[Developer guide](../developer-guide.md)
