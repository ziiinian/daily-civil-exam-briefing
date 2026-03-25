---
name: daily-civil-exam-briefing
description: Generate a daily civil-service interview current-affairs briefing in Markdown from authoritative Chinese policy and news sources. Use when asked to produce 考公早报、每日时事、面试热点、公考简报、时政采集、考公时政、面试时事、公务员面试热点, or when a workflow needs to collect the last 48 hours of official China policy/news, classify them into 8 civil-exam interview dimensions, and output a file named 考公早报_YYYY-MM-DD.md.
---

# Daily Civil Exam Briefing

## Overview

Use this skill to collect recent Chinese official-policy and public-governance news, deduplicate and classify it for civil-service interview preparation, then write a stable Markdown briefing file.

Keep the workflow deterministic: search all required queries, prefer authoritative sources, preserve source labels, and never fabricate categories with no real updates.

## Workflow

### 1) Set the run date and scope

- Determine the run date in local time.
- Treat the collection window as the most recent 48 hours.
- Name the output file exactly `考公早报_YYYY-MM-DD.md`.
- If the user did not specify an output folder, save in the current working directory or the project-designated output folder.

### 2) Run all required searches

Execute all 8 searches. Do not skip any query.

Use the current date plus, when useful, the previous date as freshness hints.

Search engine rule:

- Use the user's deep-search workflow via the `codex-deep-search` skill for all required queries.
- Treat deep search as the only collection path for this workflow unless the user later changes the rule.
- Do not use ordinary `web_search` as part of the main retrieval flow for this task.
- If deep search fails, report the failure and refine the deep-search prompt/strategy instead of silently switching search engines.

#### Round A: Source-anchored queries (4 queries)

These target specific authoritative sources by name (not by `site:` operator):

1. `人民日报 评论员文章 社论 <current-year>年<current-month>月`
2. `新华社 时政要闻 政策 <current-year>年<current-month>月<current-day>日`
3. `求是网 评论 理论文章 <current-year>年<current-month>月`
4. `中国政府网 国务院 最新政策 通知 <current-year>年<current-month>月`

#### Round B: Topic-driven queries (4 queries)

These cover the 8 interview dimensions through broader topical searches:

5. `中国 经济政策 高质量发展 改革 民生 <current-year>年<current-month>月`
6. `中国 社会治理 基层建设 乡村振兴 <current-year>年<current-month>月`
7. `中国 科技创新 数字经济 人工智能 <current-year>年<current-month>月`
8. `中国 生态环境 绿色发展 党建廉政 <current-year>年<current-month>月`

#### Round C: Supplemental queries (run only if Round A+B yield fewer than 12 items)

9. `新华社 今天 时政 <current-year>年<current-month>月<current-day>日`
10. `中国发展 最新消息 <current-year>年<current-month>月<current-day-minus-1>日`

**How to determine date variables:**
- `<current-year>`: e.g. `2026`
- `<current-month>`: e.g. `3`
- `<current-day>`: e.g. `25`
- `<current-day-minus-1>`: e.g. `24`

Search rules:

- Use the user's `codex-deep-search` workflow for all queries. Do not silently replace it with ordinary WebSearch.
- Prefer the freshest and most authoritative results.
- Aim to collect 15–25 effective items in total, but accept a smaller clean set if the 48-hour window is genuinely sparse.
- Record source, title, date if visible, link, and a 1-sentence summary candidate for each useful result.
- Ignore entertainment, sports, celebrity, and obviously irrelevant results.
- When verifying freshness: accept items published within the last 48 hours. If the exact publish date is unclear but the content clearly references very recent events (e.g., an ongoing forum or just-announced policy), treat it as likely fresh.
- Keep the extracted evidence compact and easy to deduplicate; do not dump long raw search transcripts into the final briefing.

### 3) Fetch detail pages selectively

For each promising result:

- Try to fetch the article body or readable content.
- If fetch succeeds, extract only the essential policy/event points.
- If fetch fails because the page is dynamic or blocked, keep the search-result snippet and continue.
- Do not drop a useful item solely because detailed fetch failed.

### 4) Clean, rank, and deduplicate

Apply these rules before writing:

- Assign each item to only one most-relevant category.
- Merge duplicate coverage of the same event across sources.
- Keep the most authoritative source after deduplication.
- Use this ranking priority when selecting top items:
  1. 领导人讲话
  2. 中央 / 国务院文件
  3. 评论员社论
  4. 部委政策
  5. 地方创新经验

If multiple items compete for limited space, keep the ones most useful for structure-interview discussion: policy intent, governance logic, livelihood impact, implementation challenge, or public-service relevance.

### 5) Classify into the 8 interview dimensions

Always keep all 8 sections in the final file.

1. 经济发展与高质量发展
2. 乡村振兴与城乡融合
3. 科技创新与数字中国
4. 社会治理与基层建设
5. 民生保障与公共服务
6. 生态文明与绿色发展
7. 党建廉政与干部作风
8. 国际形势与对外开放

Classification rules:

- Put each item into the single best-fit category.
- If a category has no strong item that meets freshness and relevance requirements, write `当日暂无重点更新`.
- Do not invent content to fill empty sections.

### 6) Write the briefing in the required format

Follow the exact section structure below. Keep wording concise, factual, and source-labeled.
If the evidence list is sparse but valid, still generate the full Markdown file with explicit empty sections. Use `scripts/generate_briefing_from_evidence.py` when you need a deterministic output pass from an evidence file. When you also need synced audit sidecars, pass `--stability-output` and/or `--compliance-output` in the same command so `DAILY_STABILITY_CHECK_YYYY-MM-DD.md` and `COMPLIANCE_CHECK_YYYY-MM-DD.md` are generated from the same parsed evidence. When writing Markdown evidence, include a structured `query_execution_detail` section so per-query execution status can be audited without relying only on a single summary switch.

```markdown
# 考公时事早报 | YYYY年MM月DD日

> 本早报聚焦公务员结构化面试高频考点，每日更新。

---

## 今日要闻 TOP5

1. **【标题关键词】** 一句话核心摘要（来源：xxx）
2. **【标题关键词】** 一句话核心摘要（来源：xxx）
3. **【标题关键词】** 一句话核心摘要（来源：xxx）
4. **【标题关键词】** 一句话核心摘要（来源：xxx）
5. **【标题关键词】** 一句话核心摘要（来源：xxx）

---

## 分类热点详情

### 一、经济发展与高质量发展
- **要点1**：xxx（来源：xxx）

### 二、乡村振兴与城乡融合
- 当日暂无重点更新

### 三、科技创新与数字中国
- **要点1**：xxx（来源：xxx）

### 四、社会治理与基层建设
- **要点1**：xxx（来源：xxx）

### 五、民生保障与公共服务
- **要点1**：xxx（来源：xxx）

### 六、生态文明与绿色发展
- **要点1**：xxx（来源：xxx）

### 七、党建廉政与干部作风
- **要点1**：xxx（来源：xxx）

### 八、国际形势与对外开放
- **要点1**：xxx（来源：xxx）

---

## 面试考点提示

1. 【综合分析】关于 xxx 政策的意义、挑战及对策
2. 【综合分析】如何看待 xxx 现象/趋势
3. 【计划组织】如何组织落实 xxx 工作/活动
4. 【应急应变】如果在 xxx 场景下遇到 xxx 问题如何处理
5. 【人际沟通】在推进 xxx 工作中如何协调各方关系

---

## 备考金句

"原文金句" —— 来源
"原文金句" —— 来源

---

> 采集时间：YYYY-MM-DD HH:MM
> 数据来源：人民日报、新华社、求是网、中国政府网
> 免责声明：本早报由 AI 辅助生成，仅供学习参考，请以官方原文为准。
```

Writing rules:

- Keep each bullet to at most 2 sentences.
- Label every item with its source.
- Use objective tone only.
- Rank TOP5 by importance, not by discovery order.
- Make the interview prompts directly usable for practice.
- Keep quotations short; avoid copying long passages.

### 7) Save and self-check

Apply the same-window retry rule from `references/window-policy.md`: after one broad pass and one targeted missing-bucket pass, do not keep retrying the same 48-hour window unless the user explicitly changes the constraints.


Before finishing, verify all of the following:

- The file name matches `考公早报_YYYY-MM-DD.md`.
- All 8 search queries were executed.
- Total effective items reached at least 15 unless the news cycle is genuinely sparse; if below 15, state that the day was sparse in your final note.
- TOP5 exists and is importance-sorted.
- All 8 classification sections are present.
- Empty categories explicitly say `当日暂无重点更新`.
- At least 5 interview prompts are present and cover multiple question types.
- Every key point includes a source.
- The file contains collection timestamp and disclaimer.

## Quality bar

Prefer:

- 人民日报 / 新华社 / 求是网 / 中国政府网
- recent central policy and governance signals
- items that can be translated into interview talking points

Avoid:

- unverified aggregation pages
- repeated rewrites of the same event
- speculative commentary
- overly long summaries

## Resources

- For the exact output skeleton, read `references/output-template.md`.
- For manual test and acceptance criteria, read `references/test-cases.md`.
