---
title: "Google permission and safe storage"
author: "Aangir Doshi"
date: 2026-11-19
type: research-note
status: active
srs_ids:
  - "FR-9.1"
  - "FR-9.2"
  - "FR-9.3"
  - "FR-9.4"
  - "FR-9.5"
  - "FR-9.6"
  - "FR-9.7"
  - "FR-9.8"
  - "FR-9.9"
  - "COM-1"
  - "COM-2"
  - "COM-3"
  - "COM-4"
  - "NFR-SEC"
sources:
  - "https://datatracker.ietf.org/doc/html/rfc7636"
  - "https://datatracker.ietf.org/doc/html/rfc8252"
  - "https://developers.google.com/identity/protocols/oauth2/native-app"
  - "https://developers.google.com/youtube/v3/guides/auth/installed-apps"
evidence:
  - "docs/testing/acceptance-cases.md#sec-oauth"
  - "docs/testing/acceptance-cases.md#sec-secrets"
  - "docs/testing/acceptance-cases.md#neg-auth"
  - "docs/testing/acceptance-cases.md#st-fr9"
uncertainty:
  - "Account permission and renewal are covered by mocks in the recorded run."
updated: "2026-12-04"
---

# Google permission and safe storage

OAuth lets the learner grant access through Google's permission screen without
giving FocusList their password. Read access is requested first. Extra write
permission is requested only for the first confirmed playlist action.

## Login and account checks

1. `focuslist auth login` explains the requested permissions and opens the browser.
2. A temporary listener on `127.0.0.1` receives Google's reply on this computer.
3. The reply must match the original login request. PKCE also ties the returned
   code to the app that started login, so an intercepted code is not enough.
4. The listener closes afterwards. An account needs a YouTube channel to create playlists.

The implementation uses `youtube.readonly` first and `youtube.force-ssl` for
writes, as described in [ADR-003](../../docs/adr/ADR-003-minimum-write-scope-and-elicitation.md).
Mock tests cover the permission flow; they do not establish a real consent-screen observation. Write permission alone never replaces approval of the exact playlist.

## Storage and expiry

Keep tokens and signing keys separate from SQLite, using protected OS storage or
a file accessible only to the user. Load OAuth settings from outside the repository.
Show permission status and expiry, never token values. Do not put tokens in logs,
notes, fixtures or tool responses.

The course baseline expects Testing-mode refresh tokens to expire after seven
days, with a warning from day five. If permission expires or is revoked, stop,
clear authorised local data and ask the learner to log in again. A cancelled
permission screen must not continue the action. Logout revokes access and clears
local tokens and the account's saved data.

The recorded tests use mock renewal and protected local test storage. Their scope
is stated in the final testing report.

[Source: Google installed-app guide](https://developers.google.com/identity/protocols/oauth2/native-app) ·
[SRS](../../FocusList_SRS_Condensed.docx) ·
[Account tests](../../tests/unit/test_oauth_and_storage.py) ·
[delivery record](../log.md#project-delivery)
