# Test Cases and Acceptance Criteria

## Test Case 1: Full daily run

### Input
- Trigger the skill for today's date.
- Require a complete run using the last 48 hours of information.

### Expected behavior
- Execute all 8 required searches.
- Use deep search as the primary search path.
- Collect 15–25 effective items when the news volume allows.
- Use fetched article details when available; otherwise keep search snippets.
- Deduplicate repeated coverage.
- Output all 8 categories even when some are empty.
- Produce `考公早报_YYYY-MM-DD.md` with the required section order.

### Acceptance checklist
- [ ] File name is correct.
- [ ] `## 今日要闻 TOP5` exists with 5 items.
- [ ] `## 分类热点详情` exists with 8 sub-sections.
- [ ] Empty categories use `当日暂无重点更新`.
- [ ] `## 面试考点提示` contains at least 5 items.
- [ ] Multiple interview question types are covered.
- [ ] `## 备考金句` contains 2–3 short quotes.
- [ ] Every major point includes a source label.
- [ ] Collection timestamp and disclaimer are present.

## Test Case 2: Sparse-news fallback

### Input
- Run on a date/window with fewer relevant items.

### Expected behavior
- Preserve the exact output structure.
- Leave low-signal categories as `当日暂无重点更新`.
- Do not fabricate content to satisfy category count.
- Mention sparse coverage in the completion note if effective items are under 15.
- Still produce a valid `考公早报_YYYY-MM-DD.md`, even when the clean evidence list is empty.

## Review focus

When reviewing the output, check:

1. Authority: Are the sources mainly official / central / high-authority?
2. Interview relevance: Can a student directly use this for structured interview practice?
3. Concision: Is every item short, factual, and source-labeled?
4. Stability: Would tomorrow's file follow the same shape?
5. Freshness: Do items reasonably stay inside the last 48 hours?
