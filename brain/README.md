# FocusList project notes

This folder is our shared Second Brain: research notes, decisions, review notes
and a record of AI-assisted work. Start with [index.md](index.md). The
[SRS](../FocusList_SRS_Condensed.docx) remains the source of project requirements.

## Folders

| Folder | What belongs here |
| --- | --- |
| `inbox/` | Unreviewed source captures |
| `projects/` | Project and stage reviews |
| `areas/` | Ongoing work, such as keeping test evidence up to date |
| `resources/` | Short research notes we reuse in design and development |
| `archive/` | Old or replaced notes |

These four main groups are called PARA: Projects, Areas, Resources and Archive.
Inbox and Archive may be empty; their folders are kept in Git.

## Writing and updating notes

Keep the useful finding, what we decided, supporting sources, tests and any open
question. Explain necessary technical terms in plain language. Link to detailed
code or ADRs instead of copying them into every note.

Each note starts with `title`, `author`, `date`, `type`, `status`, `srs_ids`,
`sources`, `evidence` and `uncertainty`. Keep the original author/date when editing
someone else's research; use `updated` for the edit date. Each teammate needs at
least four research notes. Record significant AI assistance in [log.md](log.md).

Use [brain-ingest](../skills/brain-ingest/SKILL.md) to add a source,
[brain-refine](../skills/brain/brain-refine/SKILL.md) to organise/check notes, and
[brain-query](../skills/brain/brain-query/SKILL.md) to answer with source links.

Keep secrets, tokens and real account data out of this folder. Use sample data
for tests. Make changes through teammate-reviewed pull requests; local test
success does not mean human approval or a real-account check has happened.
