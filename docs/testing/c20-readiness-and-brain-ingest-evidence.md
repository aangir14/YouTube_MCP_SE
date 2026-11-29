# C20 Read-Side Readiness, `brain-ingest` (SK-3), and Demo Evidence

Verified 30 November 2026 (IST) by Aangir Doshi on `main` (`17bec1b` + C20 changes). All automated checks ran in enforced offline fixture mode (`FOCUSLIST_PROVIDER=fixture`) with synthetic vaults, fixed clocks, and zero live YouTube API calls or writes. [C20 plan](../../FocusList_Commit_Plan.md#c20-deliver-brain-ingest-and-verify-read-features) · [SRS](../../FocusList_SRS_Condensed.docx) · [Stage 3 Review Draft](../stage-3-review.md)

## 1. `brain-ingest` (SK-3) Implementation and Synthetic-Vault Evaluation

- **Skill package:** [`skills/brain-ingest/SKILL.md`](../../skills/brain-ingest/SKILL.md) (validated against `SK-0` and `TBD-10` frontmatter rules).
- **Implementation:** [`src/focuslist/skills/brain_ingest.py`](../../src/focuslist/skills/brain_ingest.py) (`IngestSource`, `BrainIngestReport`, `ingest_source`).
- **Vault integration:** Writes structured YAML frontmatter notes into `brain/inbox/`, appends a catalog row to `brain/index.md`, appends a chronological capture entry to `brain/log.md` without overwriting history, and validates the resulting vault with `validate_vault`.
- **Stage 1 note count:** `brain/resources/` contains 13 existing research/decision notes (exceeding the Stage 1 minimum of 10 notes).

### Deterministic `SKE-SK3` Evaluations (Synthetic Vault)

| Case | Test ID | Input / Condition | Observed Outcome |
| :--- | :--- | :--- | :--- |
| **Positive** | [`test_ske_sk3_synthetic_source_updates_inbox_index_and_log`](../../tests/unit/test_skills_local_check_and_brain_refine.py#L261-L318) | Valid synthetic source with SRS IDs and evidence | Wrote `inbox/synthetic-read-caching-evidence.md`, preserved existing `index.md` & `log.md` rows, passed `validate_vault`, `0` YouTube calls/writes. |
| **Negative** | [`test_ske_sk3_missing_evidence_marked_and_missing_source_rejected`](../../tests/unit/test_skills_local_check_and_brain_refine.py#L321-L361) | Omitted `evidence`/`srs_ids`; then empty `sources` | Omitted optional fields marked with explicit `MISSING_EVIDENCE` / `MISSING_SRS_IDS` in `uncertainty`; empty `sources` returned `REJECTED` with zero vault writes. |
| **Boundary** | [`test_ske_sk3_duplicate_source_or_title_preserved`](../../tests/unit/test_skills_local_check_and_brain_refine.py#L364-L401) | Incoming source matching existing `resources/provider.md` | Returned `DUPLICATE` (`duplicate_of="resources/provider.md"`), preserved existing note, `index.md`, and `log.md` unchanged. |

## 2. Scripted Read-Side MCP Verification (`FR-1`–`FR-4`, `FR-6`, `FR-12`, `SK-6`)

Re-ran 28 targeted unit and MCP stdio system tests (`test_skills_local_check_and_brain_refine.py`, `test_video_discovery_stdio.py`, `test_c17_mcp_stdio.py`, `test_c19_playlist_stdio.py`, `test_mcp_handshake.py`, `test_mcp_stdio_harness.py`) — **28 passed in 39.93 s**:

| Requirement | Scripted MCP / Unit Coverage | Verified Behaviour |
| :--- | :--- | :--- |
| **FR-1, FR-6** | `tests/system/test_video_discovery_stdio.py` (`ST-FR1`) | URL/ID normalisation, `VIDEO_UNAVAILABLE` on inaccessible seed, candidate bounds, deterministic ranking, over-budget zero-call rejection. |
| **FR-2** | `tests/system/test_c17_mcp_stdio.py` (`ST-FR2`) | Equivalent channel ID/handle forms, hidden subscriber count preserved as `None`, bounded reranking. |
| **FR-3** | `tests/system/test_c17_mcp_stdio.py` (`ST-FR3`) | Authorised source selection (`likes`, `subscriptions`), watch-history disclosure present, deterministic ranked recommendations. |
| **FR-4** | `tests/system/test_c17_mcp_stdio.py` (`ST-FR4`) | Explicit period & comparison period, zero search calls, publication-date fallback disclosure where applicable. |
| **FR-6, FR-12, SK-6** | `tests/system/test_c19_playlist_stdio.py` (`ST-FR6`, `ST-FR12`, `SKE-SK6`) | `focuslist://config/scoring` parity, 501-position playlist capped at 500 with `truncated=True` (21 reads, 0 writes), 3 `playlist-audit` cases (`clean`, `findings`, `quota_denied`). |

## 3. Labelled-Seed Ranking Evaluation & Metadata Dictionary (`FR-6`, `NFR-PERF`, `TBD-4`)

### Exact Reproduction Command

```bash
FOCUSLIST_PROVIDER=fixture python -m focuslist.discovery.evaluate_ranking \
  --manifest docs/testing/ranking-evaluation-seeds.json \
  --output docs/testing/ranking-evaluation-c19-results.json \
  --benchmark
```

### Measured Results (`c08-mit6006-v1`, 20 seeds / 380 directed pairs)

| Metric | TF-IDF Baseline | Weighted FR-1 (`[0.50, 0.15, 0.10, 0.10, 0.10, 0.05]`) | Delta (Weighted − Baseline) |
| :--- | ---: | ---: | ---: |
| **Macro Precision@5** | `0.5300` | `0.5300` | `0.0000` (`-0.0700` vs `0.60` `TBD-4` provisional target) |
| **MRR** | `0.904166666667` | `0.904166666667` | `0.0000` |
| **Adjacent Score Ties** | `281` | `281` | `0` |

- **Benchmark (`NFR-PERF`, 150 candidates × 20 runs):** Measured **17.501 ms p95** (mean **13.649 ms**) on local Windows Python 3.13.13 (C19 also recorded 4.400 ms p95 on WSL Linux Python 3.12.13), well within the `≤ 500 ms` target. GitHub-hosted Ubuntu runner timing remains pending `C22`.
- **Caveats & Missing-Field Handling:** In `c08-mit6006-v1`, channel and language are constant and tags, category, dates, and runtime are unknown (contributing `0.0` with `missing_fields` and `low_confidence` flags). `TBD-4` remains open pending team review.

### Metadata & Response Dictionary

| Field | Type / Format | Semantics & Caveats |
| :--- | :--- | :--- |
| `video_id`, `canonical_url` | `str` | 11-char ID / normalised `youtube.com/watch?v=...` URL. |
| `duration_seconds`, `duration_iso`, `duration` | `int`, `str`, `str` | Integer seconds internally, ISO-8601 on wire, `mm:ss` / `h:mm:ss` for display; `None` if unknown. |
| `untrusted_metadata` | `bool` | Always `true` on remote YouTube text; control/zero-width chars stripped, descriptions capped at 500 chars. |
| `score`, `feature_trace`, `shared_terms`, `missing_fields`, `low_confidence`, `reason` | `float`, `dict`, `list[str]`, `list[str]`, `bool`, `str` | Sum of `feature_trace[*].contribution` matches `score` within `1e-6`; `shared_terms` ≤ 5; `reason` ≤ 200 chars. |
| `watch_history_disclosure` | `str` | Explicit notice that YouTube Data API v3 provides no watch history (`FR-3`). |
| `timestamp_provenance` / `undated_by_source` | `str` / `dict` | Marks genuine like/add timestamps vs disclosed publication-date fallback (`FR-4`, `TBD-3`). |

## 4. Runnable Offline Read Demo Commands & Rehearsal Trace

Run any read tool over MCP stdio in offline fixture mode using `McpStdioTestClient`:

```python
import asyncio
from pydantic import AnyUrl
from tests.mcp_harness import McpStdioTestClient

async def demo() -> None:
    async with McpStdioTestClient(provider="fixture") as client:
        await client.call_tool_json("get_video_details", {"video_url_or_id": "syn_vid0001"})
        await client.call_tool_json("similar_videos", {"video_url_or_id": "syn_vid0001", "limit": 3})
        await client.call_tool_json("similar_channels", {"channel_url_handle_or_id": "UCsyn_chan_0000000000001", "limit": 3})
        await client.call_tool_json("recommend_videos", {"sources": ["likes", "subscriptions"], "topic": "recursion", "limit": 3})
        await client.call_tool_json("analyse_engagement", {
            "sources": ["likes"],
            "period": {"start": "2026-11-01", "end": "2026-11-20"},
            "comparison_period": {"start": "2026-10-01", "end": "2026-10-20"},
        })
        await client.session.read_resource(AnyUrl("focuslist://config/scoring"))

asyncio.run(demo())
```

### Rehearsed Scripted MCP Stdio Trace (30 November 2026)

- **Server handshake:** `14` tools registered, `provider="fixture"`, `0` writes.
- `get_video_details`: `ok=True`, `quota_used=0` (1 cache hit), `search_calls=0`.
- `similar_videos`: `ok=True`, `quota_used=1`, `cache_hits=5`, `search_calls=2`.
- `similar_channels`: `ok=True`, `quota_used=2`, `cache_hits=2`, `search_calls=2`.
- `recommend_videos`: `ok=True`, `quota_used=2`, `cache_hits=9`, `search_calls=3`.
- `analyse_engagement`: `ok=True`, `quota_used=1`, `cache_hits=6`, `search_calls=0`.
- `focuslist://config/scoring`: returned active JSON weights cleanly.
- **Interactive AI client / MCP Inspector (`TBD-2`):** Scripted stdio client rehearsal completed above; interactive GUI AI client rehearsal remains pending owner verification in the desktop client.
