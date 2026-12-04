# ADR-003 Google permission and human approval

**Recorded:** 25 November 2026 · **Owner:** Aangir Doshi · **Status:** Implemented

**Requirements:** FR-7, FR-9, security.

## Decision

Request `youtube.readonly` for reads. Request the additional `youtube.force-ssl`
write scope only for the first confirmed playlist action. The code recognises
`youtube` as the documented alternative write grant. Permission settings and tokens
are stored outside the repository.

Google permission and approval of a playlist are separate. A client supporting MCP
confirmation collects the learner's decision. Otherwise the interactive
`focuslist approve <proposal_id>` command displays the stored proposal and records
the decision. Passing a token by itself does not record human approval.

## Verification

Mock OAuth tests cover read/write permissions, cancellation, expiry, channel checks,
logout and purge. A scripted MCP client tests the confirmation exchange. The test
record describes its scope; it is not a real-account or desktop UI observation.

[Research: account permission](../../brain/resources/oauth-lifecycle-and-safe-storage.md) ·
[Account tests](../../tests/unit/test_oauth_and_storage.py) ·
[Approval tests](../../tests/system/test_c18_playlist_stdio.py) ·
[Testing](../testing.md)
