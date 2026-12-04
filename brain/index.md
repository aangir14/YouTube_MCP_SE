# FocusList notes index

**Updated 4 December 2026.** This index links the important notes. Author, source,
requirement and test details are kept in each note, rather than repeated here.

## Stage reviews and ongoing work

- [Stage 1 requirements review](../docs/stage-1-review.md)
- [Stage 2 design review](projects/stage-2-review.md)
- [Stage 3 testing review](projects/stage-3-review.md)
- [Stage 4 demonstration review](../docs/stage-4-review.md)
- [Test results and note organisation](areas/verification-and-evidence.md)
- [Work log and development notes](log.md)

## Research notes

| Topic | Author | Requirements |
| --- | --- | --- |
| [Accessing YouTube data](resources/official-api-provider-design.md) | Aangir Doshi | FR-11, COM |
| [API limits and saved data](resources/quota-budgeting-and-caching.md) | Aangir Doshi | FR-10, FR-11, DB |
| [Google permission and storage](resources/oauth-lifecycle-and-safe-storage.md) | Aangir Doshi | FR-9, security |
| [Testing without a real account](resources/fixture-provider-and-ci-isolation.md) | Aangir Doshi | FR-11, TQ-1–TQ-6 |
| [Project licence](resources/licensing-and-distribution.md) | Aangir Doshi | L, licence record |
| [Finding related videos](resources/candidate-retrieval-and-tfidf.md) | Harshil Srivastav | FR-1–FR-3, FR-6 |
| [Missing video details](resources/missing-metadata-and-sparse-fixtures.md) | Harshil Srivastav | FR-1–FR-4, FR-6 |
| [Dates for activity charts](resources/account-activity-timestamp-provenance.md) | Harshil Srivastav | FR-3, FR-4 |
| [Ranking quality](resources/ranking-evaluation-metrics.md) | Harshil Srivastav | FR-6, TQ-3 |
| [Selecting a playlist](resources/playlist-constraints-and-duration-solver.md) | Ayush Patel | FR-5 |
| [Showing the proposal](resources/proposal-disclosure-and-metadata-sanitization.md) | Ayush Patel | FR-5, FR-7, UI-1 |
| [Approval, resume and undo](resources/confirmation-gate-and-action-lifecycle.md) | Ayush Patel | FR-5, FR-7, DB |
| [Skill files and checks](resources/skill-format-and-upstream-specification.md) | Ayush Patel | SK-0–SK-6 |

There are four research notes from each teammate and one additional licence
note. Editing their wording does not change original authorship.

## Design and test evidence

[Design and UML](../docs/design.md) · [ADRs](../docs/adr/) ·
[Testing](../docs/testing.md) · [Defects](../docs/defects.md) ·
[Requirement-to-test table](../docs/traceability.md) ·
[Submission test record](../docs/testing.md#execution-results)

## Project status

The course features, SRS extensions and six skills are implemented and tested.
The final [test report](../docs/testing.md) records actual results and their scope.
Measured limits, such as ranking quality and unknown like-event dates, are
reported with those results instead of maintained as implementation task lists.

[Delivery and AI history](log.md#project-delivery) ·
[Licence record](../docs/licenses/README.md)
