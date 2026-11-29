---
name: brain-ingest
description: Ingest a supplied source into brain/inbox/ with structured YAML frontmatter, evidence summary, explicit uncertainty markers, and non-destructive updates to brain/index.md and brain/log.md.
---

# brain-ingest (SK-3)

Capture external or internal research sources into the FocusList Second Brain (`brain/`) in compliance with **SB-1–SB-6** and **SK-3**.

## Linked Second Brain Evidence

- [FocusList Second Brain Conventions](../../brain/README.md)
- [FocusList Second Brain Master Index](../../brain/index.md)
- [Agent Skill Format, Frontmatter Standards, and Upstream Tool Specification](../../brain/resources/skill-format-and-upstream-specification.md)

## Execution Protocol

Run `focuslist.skills.brain_ingest.ingest_source(vault_root, record)` against a vault copy or working branch (`0` YouTube API calls, `0` YouTube writes):

1. **Validate Required Provenance**: Require `title`, `sources`, `author`, and `date` (`YYYY-MM-DD`). Reject missing required inputs or any detected secret/token pattern without modifying the vault.
2. **Detect Duplicates Non-Destructively**: Check `inbox/`, `projects/`, `areas/`, `resources/`, and `archive/` for matching normalized title, source URI, or target filename. Preserve existing notes without overwriting.
3. **Mark Missing Claims Explicitly**: When optional fields (`srs_ids`, `evidence`, `summary`, `uncertainty`) are omitted, record explicit `MISSING_*` markers in `uncertainty` and the note body instead of fabricating sources.
4. **Write Inbox Note & Update Index/Log**: Write `brain/inbox/<slug>.md` using standard YAML frontmatter, append a row to `brain/index.md`, append a chronological entry to `brain/log.md`, and run `validate_vault`.

## Deterministic Evaluation Cases (`SKE-SK3`)

1. **Synthetic Source Ingestion (Positive)**: Ingests a valid synthetic source into `inbox/`, updates `index.md` and `log.md` while preserving existing entries, and passes `validate_vault` with `0` YouTube calls/writes.
2. **Missing Required Evidence / Fields (Negative)**: Marks omitted `evidence` / `srs_ids` explicitly in `uncertainty` without fabricating sources, and rejects inputs missing required `sources` or `title` with zero vault writes.
3. **Duplicate Source / Title Handling (Boundary)**: Detects an existing note with the same title or source and returns `DUPLICATE` without overwriting the existing note, `index.md`, or `log.md`.
