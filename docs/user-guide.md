# FocusList user guide

Start with the [fixture quick start](../README.md#quick-start-and-setup) and verify the connection with a request for video details for `syn_vid0001`. Use the checkout as the MCP process working directory for access to the skill files. If your client has no working-directory setting, launch the server through a local wrapper that first changes into the checkout. Put local state in a user-owned folder by setting `FOCUSLIST_DB_PATH` and `FOCUSLIST_AUTH_STORE_DIR` to absolute paths.

| Task | MCP entry point |
| --- | --- |
| Inspect a YouTube video and find related videos or channels | `get_video_details`, `similar_videos`, `similar_channels` |
| Discover recommendations or review engagement | `recommend_videos`, `analyse_engagement` |
| Inspect playlist contents, runtime, duplicates and unavailable items | `analyse_playlist`, `audit_playlist` |
| Inspect the current quota and estimate an operation | `get_quota_status`, `estimate_quota` |
| Check the current authorization | `auth_status` |

In the supplied fixtures, prompts for [video-to-playlist](../skills/video-to-playlist/SKILL.md) and [playlist-audit](../skills/playlist-audit/SKILL.md) provide complete walkthroughs. Scoring responses explain available signals and missing fields. Engagement timestamps identify publication-date fallback where applicable.

Example prompts for a connected client

- “Show me the title, duration, and missing metadata for `syn_vid0001`.”
- “Find related videos for `syn_vid0001` and explain why each one ranked.”
- “Build a two-hour English study playlist on recursion with videos up to 20 minutes. Show me the proposal and wait for my approval.”

If a request exceeds budget, use `estimate_quota` to choose a smaller request before trying again. If a video is unavailable, choose another seed. An expired grant requires a fresh login before live account work.

## Create or recover a playlist

The completed product workflow has five steps:

1. Read the starting video and show its details.
2. Find related videos and collect the topic, duration, per-video limit and language.
3. Show the exact playlist, order, total time, privacy and API cost, then wait.
4. Create only after a separate explicit approval of that proposal.
5. Analyse the resulting playlist and show a short summary.

Review the proposal before confirming it. Accept or decline in a separate turn via the client's MCP confirmation prompt. For clients without elicitation, review the same proposal with `focuslist approve <proposal_id>` in an interactive local terminal using the same configuration. The client then uses the unchanged proposal ID and confirmation token with `confirm_playlist`. A change to the request requires a fresh proposal.

If creation is interrupted, `resume_playlist` proposes only the remaining confirmed work after reconciliation. `undo_playlist` proposes deletion of an eligible FocusList-created playlist within the retention window. Both require their own separate review and confirmation.

## Use an authorised test account

Follow the [OAuth setup and quota runbook](developer-guide.md#scheduled-smoke-and-reauthorisation). Inspect your authorised scopes and token age with `focuslist auth status`. Use `focuslist auth logout` to revoke the grant and clear local authorised cache, and `focuslist purge --help` to choose which local data to remove. Review the [privacy notice](privacy.md) before using a live account with an AI client.

FocusList is an independent course project with no Google or YouTube sponsorship or endorsement. Video and channel links point to YouTube. [YouTube Branding Guidelines](https://developers.google.com/youtube/terms/branding-guidelines)
