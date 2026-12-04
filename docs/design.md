# FocusList design

**Submission 2 · 4 December 2026**

FocusList helps a learner find YouTube videos and build a playlist within a time
limit. The learner uses an AI client, which calls our local MCP server. MCP is the
connection that lets the AI client use the project's tools.

The [SRS](../FocusList_SRS_Condensed.docx) defines the project requirements.
We use only the official YouTube Data API. Tests use sample data instead of a real
account. This is Project 1, so the Financial Ledger ER diagram is not required.

## System architecture

```mermaid
flowchart TD
    User["Learner"] <--> Client["AI client"]
    Client <-->|"MCP tools"| Server["FocusList server"]
    Server --> Features["Find videos, analyse activity and plan playlists"]
    Features --> Provider["VideoProvider: access to video data"]
    Provider --> Sample["Sample data for tests"]
    Provider --> YouTube["Official YouTube API"]
    Server <--> Database[("Local SQLite database")]
```

| Part | What it does |
| --- | --- |
| AI client | Understands the request, shows results and asks for approval |
| MCP server | Checks inputs and calls the correct tool |
| Discovery services | Find similar videos/channels and analyse account activity |
| Playlist services | Select videos, show a proposed playlist and create it after approval |
| VideoProvider | Gives the same data access methods for real API data and sample data |
| SQLite database | Stores saved video details, API usage, proposals and playlist progress |
| Skills | Give step-by-step instructions for common tasks and note maintenance |

Google API code stays in `src/focuslist/platform/`. Other parts use
`VideoProvider`. Messages used by MCP are kept separate from diagnostic messages.

## Main design choices

- Compare video titles, descriptions, tags and other details to find related videos.
  Text comparison uses TF-IDF and cosine similarity: important shared words help
  identify similar videos. Other factors include duration, language and category.
- Select videos that meet the topic, total duration, maximum video length and
  language requirements. Report clearly when the requested combination is impossible.
- Save a proposed playlist before creating it. Approval applies to that exact
  list; changing the list requires fresh approval.
- Check the API usage allowance before making calls. Reuse saved data when possible.
- Keep Google permissions and private keys outside the repository. Video text
  cannot approve an action or change the workflow.
- Record completed steps so a failed playlist creation can be reported safely.
  Resume and deletion each require a new review and approval.

## UML class diagram

This shows the main classes and how they work together. The real and sample
providers both follow the `VideoProvider` interface.

```mermaid
classDiagram
    class VideoProvider {
        +get_video_details()
        +search_video_ids()
        +create_playlist()
    }
    class LiveVideoProvider
    class FixtureVideoProvider
    class PlaylistApprovals {
        +issue()
        +record_human_decision()
    }
    class PlaylistExecution {
        +confirm()
        +propose_resume()
        +propose_undo()
    }
    class FocusListStorage {
        +save_proposal()
        +record_write_progress()
    }
    VideoProvider <|-- LiveVideoProvider
    VideoProvider <|-- FixtureVideoProvider
    PlaylistExecution --> PlaylistApprovals : checks approval
    PlaylistExecution --> VideoProvider : accesses videos
    PlaylistApprovals --> FocusListStorage
    PlaylistExecution --> FocusListStorage
```

## UML sequence diagram

The server does not create the playlist when it returns a proposal. It waits for
the learner's separate approval.

```mermaid
sequenceDiagram
    actor Learner
    participant Client as AI client
    participant Server as FocusList
    participant Data as VideoProvider
    Learner->>Client: Video and learning goal
    Client->>Server: Get details and similar videos
    Server->>Data: Read video data
    Data-->>Server: Video details
    Server-->>Client: Ranked videos
    Learner->>Client: Topic, duration and language
    Client->>Server: Propose playlist
    Server-->>Client: Exact list, total time and API cost
    Client-->>Learner: Show proposal and wait
    Learner->>Client: Approve
    Client->>Server: Confirm the same proposal
    Server->>Data: Create playlist and add approved videos
    Server-->>Client: Playlist result and analysis
    Client-->>Learner: Show summary
```

## UML state diagram

A changed or expired proposal cannot use its earlier approval. If creation fails,
we keep the known progress and ask again before resuming or deleting anything.

```mermaid
stateDiagram-v2
    [*] --> Proposed
    Proposed --> Creating: Approved and checks pass
    Proposed --> Superseded: Learner changes the request
    Proposed --> Expired: Time limit reached
    Creating --> Created: All videos added
    Creating --> Partial: Some steps fail
    Partial --> Creating: New resume proposal approved
    Created --> Deleted: New deletion proposal approved
    Partial --> Deleted: New deletion proposal approved
    Deleted --> [*]
```

## Stored data and safety

SQLite stores saved API responses, daily API use, playlist proposals, approvals,
completed steps and action history. Saved account data is removed on logout or
purge. Passwords and access tokens are never placed in test data or repository files.

Only playlists recorded as created by FocusList can be offered for deletion.
Repeating a successful confirmation returns the saved result rather than creating
another playlist. Missing video details are reported instead of guessed.

## Decision and verification index

ADRs record why the team chose a design. Each links to a supporting Second Brain note.

| Decision | Record |
| --- | --- |
| Python, MCP and project structure | [ADR-001](adr/ADR-001-service-architecture-and-contracts.md) |
| Similarity scoring and evaluation | [ADR-002](adr/ADR-002-discovery-analytics-and-ranking-evaluation.md) |
| Google permissions and confirmation | [ADR-003](adr/ADR-003-minimum-write-scope-and-elicitation.md) |
| Playlist approval and failure handling | [ADR-004](adr/ADR-004-playlist-action-lifecycle-and-threat-model.md) |
| Official YouTube API access | [ADR-005](adr/ADR-005-official-youtube-provider-mapping.md) |
| Database, API limits and account storage | [ADR-006](adr/ADR-006-platform-storage-quota-and-write-contracts.md) |
| Required skill folders | [ADR-007](adr/ADR-007-submission-skill-layout.md) |

See [testing](testing.md), [traceability](traceability.md) and the
[Stage 2 review](../brain/projects/stage-2-review.md). The
[Stage 3 review](../brain/projects/stage-3-review.md#verification-scope)
records what was verified and the limits of the results.
