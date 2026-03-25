# Search Strategy v2

## Problem observed in v1

The v1 strategy used `site:people.com.cn 2026-03-24` style queries. This consistently failed because:

- Official Chinese sites are indexed with delays (sometimes 12-24 hours).
- Snippets often show relative dates ("今天", "昨日") rather than ISO dates.
- The `site:` operator combined with exact dates is too restrictive for Chinese content.
- Some authoritative pages live on subdomains (news.cn vs xinhuanet.com, paper.people.com.cn vs people.com.cn).

## v2 Strategy: Natural-language queries with month-level anchoring

### Core principle

Use **source name + topic keywords + month-level date hint** instead of `site: + exact date`.

Example:
- Bad: `site:people.com.cn 2026-03-25 评论员文章`
- Good: `人民日报 评论员文章 社论 2026年3月`

### Query structure

#### Round A: Source-anchored (4 queries)
Target the 4 primary sources by name:
1. 人民日报 (People's Daily) — editorials, commentary
2. 新华社 (Xinhua) — policy news, leadership activities
3. 求是网 (Qiushi) — theory articles, party commentary
4. 中国政府网 (gov.cn) — State Council documents, notices

#### Round B: Topic-driven (4 queries)
Cover the 8 interview dimensions through broad topical searches:
5. Economy + reform + livelihood
6. Social governance + rural revitalization
7. Technology + digital economy + AI
8. Environment + green development + party building

#### Round C: Supplemental (conditional)
Only run if Round A+B yield fewer than 12 items:
9. Breaking news query with today's exact date
10. Yesterday's date for recently indexed content

### Source priority (unchanged from v1)

1. 人民日报 / 人民网 / 中国共产党新闻网
2. 新华社 / 新华网 / news.cn
3. 求是网
4. 中国政府网 / 国务院 / 部委官网
5. 其他权威央媒或部委/地方政府站点

### Freshness verification

After gathering candidates, apply a two-tier freshness check:

**Tier 1 (primary_48h):** Items with verifiable publish dates within the last 48 hours.

**Tier 2 (recent_context):** Items without exact dates but clearly referencing very recent events (e.g., an ongoing conference, a just-announced policy). These are acceptable but should be marked with lower confidence.

Verification order:
1. Article page publish timestamp
2. Search result date metadata
3. Content references to specific recent events/dates
4. If none of the above, mark as unverifiable and exclude

### Content relevance filter for civil-service interviews

Not all government news is useful for interview prep. Prioritize:

**High value (keep):**
- Leadership speeches with governance philosophy
- Major policy announcements with social impact
- Reforms touching citizens' lives (education, healthcare, housing, employment)
- Governance innovation at local levels
- Party building and anti-corruption campaigns
- International diplomacy with strategic significance

**Low value (filter out):**
- Routine administrative notices (chemical registration, radiation inspection)
- Personnel appointments at department level
- Technical standards and specifications
- Procedural government procurement notices
- Statistical bulletins without policy implications

### Evidence format

Each evidence line:

`标题｜来源｜日期｜链接｜一句摘要`

Optional audit fields:

`｜source_tier=S｜window_tier=primary_48h｜confidence=high`

### Success bar

A run is considered useful if:
- All 8+ search queries were attempted
- At least 10 verified evidence items collected
- Items cover at least 4 of the 8 interview dimensions
- No fabricated content
- Final output identifies sparse categories explicitly
