---
name: brain-query
description: Answer architecture and requirement questions using cited Second Brain notes, identify evidence gaps explicitly, and generate reviewable ADR or SRS drafts for team PR review.
---

# brain-query (SK-5)

Retrieve grounded answers and draft reviewable specification updates from `brain/` in compliance with **SB-1–SB-6** and **SK-5**.

## Linked Second Brain Evidence

- [FocusList Second Brain Conventions](../../../brain/README.md)
- [FocusList Second Brain Master Index](../../../brain/index.md)
- [Agent Skill Format, Frontmatter Standards, and Upstream Tool Specification](../../../brain/resources/skill-format-and-upstream-specification.md)

## Execution Protocol

Run `focuslist.skills.brain_query.query_vault(vault_root, question)` or `draft_spec_update(...)` (`0` YouTube API calls, `0` YouTube writes):

From the repository root after installing `.[dev]`:

```bash
python -c "from pathlib import Path; from focuslist.skills.brain_query import query_vault; print(query_vault(Path('brain'), 'quota budgeting'))"
```

Inspect `supported`, `citations` and `evidence_gaps` in the returned report.
Keep draft specifications on the working branch for teammate PR review.
See [current evaluation results](../../../docs/testing.md#skill-evaluation-results).

For a requested specification draft, call `draft_spec_update` with explicit
`target_kind='adr'` or `'srs'`, `topic`, `question`, the actual `author` and
current `date`; the helper's legacy default date must not be used for a new draft.
Inspect `status`, `review_required` and `draft_markdown`. Save the reviewed draft
to the requested working-branch path, repair note links relative to that path,
and include it in the team's PR workflow. The helper returns text and never
writes the canonical SRS or ADR by itself.

1. **Retrieve & Cite Notes**: Search indexed PARA notes and cite exact relative paths, titles, authors, and `srs_ids`.
2. **Surface Evidence Gaps**: Flag missing `evidence` links, `MISSING_*` uncertainty markers, `draft` status notes, or unsupported queries without fabricating citations.
3. **Draft Within PR Workflow**: Generate reviewable ADR or SRS drafts with `review_required=True` and a PR checklist, leaving canonical docs untouched until reviewed.

## Deterministic Evaluation Cases (`SKE-SK5`)

1. **Cited Vault Answer (Positive)**: Answers a domain question from indexed notes with accurate note paths, titles, and SRS IDs.
2. **Reviewable ADR/SRS Draft (Boundary)**: Produces a grounded `DRAFT_READY` ADR/SRS update with `review_required=True` and zero canonical file mutations.
3. **Evidence / Citation Gap (Negative)**: Returns `supported=False` and explicit `evidence_gaps` when no indexed note supports the query, and flags `MISSING_*` / unverified draft notes.
