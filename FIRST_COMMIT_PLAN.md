# FIRST_COMMIT_PLAN

Recommended first public commit contents:

## Keep in first commit

### Core project files
- `README.md`
- `LICENSE`
- `.gitignore`
- `.env.example`
- `RELEASE_CHECKLIST.md`

### Skill implementation
- `skill/SKILL.md`
- `skill/README_用途与用法.md`
- `skill/scripts/generate_briefing_from_evidence.py`
- `skill/references/deep-search-prompt-daily-stable.md`
- `skill/references/output-template.md`
- `skill/references/search-strategy.md`
- `skill/references/structured-evidence-schema.md`
- `skill/references/test-cases.md`
- `skill/references/window-policy.md`

### Repo-local runnable workflow
- `scripts/run_codex_deep_search.sh`
- `scripts/run_daily_briefing.sh`

### Public sample evidence
- `evidence/README.md`
- `evidence/daily-civil-exam-briefing-2026-03-24-clean-evidence.md`
- `evidence/full-eight-query-rerun-2026-03-24.md`
- `evidence/codex-deep-search-rerun-2026-03-25-v2.md`

### Public sample outputs
- `output/README.md`
- `output/考公早报_2026-03-24_每日稳定版.md`
- `output/DAILY_STABILITY_CHECK_2026-03-24.md`
- `output/COMPLIANCE_CHECK_2026-03-24.md`
- `output/考公早报_2026-03-25_深度搜索版.md`
- `output/DAILY_STABILITY_CHECK_2026-03-25_深度搜索版.md`
- `output/COMPLIANCE_CHECK_2026-03-25_深度搜索版.md`

## Exclude from first public commit

- `private-archive/` (already git-ignored)
- machine-specific metadata files
- temporary debugging variants
- stale WebSearch-era reruns that no longer represent the default workflow
- packaged artifacts that can be regenerated locally

## Suggested commit message

```text
feat: open-source daily civil exam briefing workflow with codex deep-search pipeline
```
