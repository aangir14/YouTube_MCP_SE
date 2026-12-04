# Stage 4 workflow review

**Recorded:** 30 November 2026 · **Lead:** Ayush Patel

The implemented course workflow was exercised through a scripted MCP client:
read video details, find similar videos, show a constrained proposal, wait for a
separate decision, create the approved playlist and analyse it.

Tests cover unchanged proposal details, decline without writes, edits needing
fresh approval, insufficient API allowance, partial creation, resume and undo.
All six skills have three repeatable cases. Build, coverage and test results are
recorded in the final testing report.

The recorded demonstration uses sample data. Its results establish the local MCP
workflow rather than a live YouTube account or a specific desktop AI client's UI.

[Workflow instructions](user-guide.md#create-or-recover-a-playlist) ·
[Product tests](../tests/system/test_c21_skills_and_demo_stdio.py) ·
[Testing](testing.md) · [Stage 3](../brain/projects/stage-3-review.md)
