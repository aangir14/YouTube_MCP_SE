# FocusList privacy notice

In fixture mode FocusList serves local synthetic data. In live mode FocusList sends the requested search terms, public IDs and authorised account operations to the official YouTube Data API. Google OAuth uses read-only consent for discovery and analytics. Playlist mutations require approval of the exact stored action and incremental write consent when needed.

FocusList stores tokens in the OS keyring where available or in a user-only credential store outside the repository. The SQLite database stores quota and cache data, including authorised activity for the current account when requested. Default cache lifetimes are 24 hours for public metadata and six hours for authorised account data, with a 30-day hard cache limit. Saved proposal details and playlist history are held locally to support review and recovery.

An MCP tool or resource response is passed to your AI client, which may send it to a configured model provider or retain it in chat history. Depending on the tool and your account mode, this can include public metadata, snippets of authorised activity, analysis summaries and playlist proposals. Review the client's privacy and retention settings before querying private account activity. Titles and descriptions are treated as untrusted metadata.

Use `focuslist auth logout` to revoke the grant and purge authorised account cache. Use `focuslist purge --help` to inspect available local deletion options. AI-client chat history and YouTube playlists are managed separately from the local cache. [Google Privacy Policy](https://policies.google.com/privacy) · [YouTube Terms of Service](https://www.youtube.com/t/terms)
