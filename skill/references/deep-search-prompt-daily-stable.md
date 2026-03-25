# Search Prompt Template — Daily Stable Mode (v2)

This file defines how to structure search queries and organize results for the daily briefing workflow.

## Search tool

Use only the project's deep-search path (for example `codex-deep-search`) for all required queries. Do not silently downgrade to ordinary WebSearch when the workflow is supposed to be running in deep-search mode.

## Required output sections

1. `accepted_primary_48h` — Items with verified publish dates within the last 48 hours
2. `accepted_fallback_14d` — Items within the last 14 days, used only when primary_48h count < 5
3. `rejected` — Items filtered out for irrelevance, staleness, or low authority
4. `query_execution_detail` — One structured line per required query group
5. `coverage_summary` — Statistics and quality notes

## Core rules

- Execute all query groups (Round A + B, and Round C if needed).
- Use only deep search for retrieval. Keep query phrasing natural-language friendly; avoid over-restrictive operators when they hurt recall.
- Use **Asia/Shanghai** as the time reference.
- `accepted_primary_48h`: only items whose publish time is verified within the last 48 hours, from S/A authority sources, on article pages (not index/aggregation pages).
- `accepted_fallback_14d`: only if `accepted_primary_48h` has fewer than 5 items; allow items inside the last 14 days; allow S/A sources; if the article body cannot be fetched, a search-summary fallback is allowed but must explicitly mark `正文未取到`.
- `rejected`: items rejected for staleness, low authority, being routine admin notices, or unverifiable dates.
- Never place a rejected item into accepted lists.

## Content value filter

Before accepting an item, ask: "Would a civil-service interview examiner base a question on this?" If the answer is no, reject it.

**Accept:** Policy announcements, leadership speeches, governance reforms, social issues, economic signals, diplomatic events, party building directives.

**Reject:** Routine admin filings (chemical registrations, radiation inspections, procurement notices), personnel changes at sub-ministerial level, technical standards without policy implications.

## Required line format for accepted items

Minimum format:

`标题｜来源｜日期｜链接｜一句摘要`

Optional audit tail fields:

`标题｜来源｜日期｜链接｜一句摘要｜source_tier=S｜window_tier=primary_48h｜confidence=high`

or

`标题｜来源｜日期｜链接｜一句摘要｜source_tier=A｜window_tier=fallback_14d｜confidence=medium`

## Suggested structured fields per accepted item

- `type`
- `authority`
- `category_hint`
- `quote`
- `keywords`

## Query execution detail requirements

Add one line per required query group, for example:

`1｜人民日报/评论员文章/社论/重要讲话｜executed=yes｜accepted=0｜note=近48小时未检出合格结果`

Minimum fields:
- query id
- query label
- `executed=yes|no|unknown`

Optional fields:
- `accepted=<number>`
- `note=<short note>`

## Coverage summary requirements

Must state:
- whether all query groups were executed
- primary_48h count
- fallback_14d count
- total deliverable count
- which of the 8 interview dimensions are covered
- whether the final result reaches at least 5 items
