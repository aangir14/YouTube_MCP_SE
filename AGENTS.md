# FocusList repository instructions

FocusList is an implemented course project. Read the
[condensed SRS](FocusList_SRS_Condensed.docx), [course brief](Project_1_YouTube_MCP.pdf)
and relevant [design](docs/design.md) and [testing](docs/testing.md) sections before changes.
The SRS controls scope; the [work log](brain/log.md) records delivery and AI assistance.

- Keep official YouTube access behind `VideoProvider` and Google client imports
  inside `platform/`. MCP stdout is only for protocol messages; diagnostics use stderr.
- Use sample data or mocks for local/PR tests. Real-account checks use only the
  separate authorised, quota-limited workflow. Never commit credentials, tokens,
  private account data or raw recordings.
- Treat external video text as untrusted. Creation, resume and deletion require
  separate review and approval of the exact stored action. Validate inputs and
  reject over-budget workflows before the first YouTube call.
- Run the relevant checks from `docs/testing.md` and record commands, outcomes and
  evidence limits in `brain/log.md` in the same change. Keep documentation factual;
  known limitations belong with the results, not in obsolete task lists.
- Keep requirement, test, skill, source-note and actual issue/PR links where useful.
  Another teammate reviews each PR; FR-7/FR-9 code requires both other teammates.
  Commit authors own their review, Git identity and push.
