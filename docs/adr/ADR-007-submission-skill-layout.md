# ADR-007 Second Brain skill folders

**Recorded:** 4 December 2026 · **Status:** Implemented

**Requirements:** SK-0, SK-4, SK-5, SE, SB.

## Decision

Store the two required Second Brain skills at:

- `skills/brain/brain-refine/SKILL.md`
- `skills/brain/brain-query/SKILL.md`

Keep their Python functions in the existing package. The skill checker reads
these folders and the other top-level skill folders. It rejects invalid files
and duplicate skill names. One copy of each skill avoids conflicting instructions.

## Verification

All six skill files and their evaluations pass. The folder test checks valid
nested skills, invalid instructions and a duplicate copy.

[Research: skill format](../../brain/resources/skill-format-and-upstream-specification.md) ·
[Folder tests](../../tests/unit/test_skills_local_check_and_brain_refine.py) ·
[Results](../testing.md#skill-evaluation-results)
