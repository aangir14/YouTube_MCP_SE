---
name: brain-query
description: Answer architecture and requirement questions using cited Second Brain notes, identify evidence gaps explicitly, and generate reviewable ADR or SRS drafts for team PR review.
---

# brain-query (SK-5)

Retrieve grounded answers and draft reviewable specification updates from `brain/` in compliance with **SB-1–SB-6** and **SK-5**.

## Linked Second Brain Evidence

- [FocusList Second Brain Conventions](../../brain/README.md)
- [FocusList Second Brain Master Index](../../brain/index.md)
- [Agent Skill Format, Frontmatter Standards, and Upstream Tool Specification](../../brain/resources/skill-format-and-upstream-specification.md)

## Execution Protocol

Run `focuslist.skills.brain_query.query_vault(vault_root, question)` or `draft_spec_update(...)` (`0` YouTube API calls, `0` YouTube writes):

1. **Retrieve & Cite Notes**: Search indexed PARA notes and cite exact relative paths, titles, authors, and `srs_ids`.
2. **Surface Evidence Gaps**: Flag missing `evidence` links, `MISSING_*` uncertainty markers, `draft` status notes, or unsupported queries without fabricating citations.
3. **Draft Within PR Workflow**: Generate reviewable ADR or SRS drafts with `review_required=True` and a PR checklist, leaving canonical docs untouched until reviewed.

## Deterministic Evaluation Cases (`SKE-SK5`)

1. **Cited Vault Answer (Positive)**: Answers a domain question from indexed notes with accurate note paths, titles, and SRS IDs.
2. **Reviewable ADR/SRS Draft (Boundary)**: Produces a grounded `DRAFT_READY` ADR/SRS update with `review_required=True` and zero canonical file mutations.
3. **Evidence / Citation Gap (Negative)**: Returns `supported=False` and explicit `evidence_gaps` when no indexed note supports the query, and flags `MISSING_*` / unverified draft notes.
