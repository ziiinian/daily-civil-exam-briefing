# daily-civil-exam-briefing

A reproducible **Codex deep-search workflow** for generating a daily Chinese civil-service interview current-affairs briefing（考公时事早报）from authoritative policy/news sources.

This repository packages the full pipeline:

- deep-search collection
- structured evidence output
- deterministic Markdown briefing generation
- stability/compliance sidecars
- sample evidence and sample outputs

## Why this project exists

Preparing a strong civil-service interview briefing is not just about collecting links.
The useful workflow is:

1. search authoritative sources consistently
2. keep evidence structured and auditable
3. separate fresh-window results from fallback-window results
4. generate a stable daily briefing format
5. make the result reusable for interview practice

This repository turns that workflow into a reusable open-source project.

## What you get

### 1. Default deep-search-first workflow

The repository is designed around **Codex deep-search as the default retrieval path**.
It is not a plain search scraper.

### 2. Structured evidence

Evidence files are written in auditable sections such as:

- `accepted_primary_48h`
- `accepted_fallback_14d`
- `rejected`
- `query_execution_detail`
- `coverage_summary`

### 3. Deterministic final outputs

From the evidence file, the generator produces:

- `考公早报_YYYY-MM-DD_深度搜索版.md`
- `DAILY_STABILITY_CHECK_YYYY-MM-DD_深度搜索版.md`
- `COMPLIANCE_CHECK_YYYY-MM-DD_深度搜索版.md`

### 4. Repo-local runnable scripts

This repo includes runnable scripts so users do not need to depend on the original personal workspace path.

## Repository structure

```text
.
├── README.md
├── LICENSE
├── .env.example
├── RELEASE_CHECKLIST.md
├── FIRST_COMMIT_PLAN.md
├── skill/
│   ├── SKILL.md
│   ├── README_用途与用法.md
│   ├── scripts/
│   │   └── generate_briefing_from_evidence.py
│   └── references/
├── scripts/
│   ├── run_codex_deep_search.sh
│   └── run_daily_briefing.sh
├── evidence/
├── output/
└── dist/
```

## Requirements

### Required

- `bash`
- `python3`
- `codex` CLI in `PATH`
- a valid OpenAI/Codex API key

### Optional

- `timeout` or `gtimeout`
- a local OpenClaw gateway if you want completion wake callbacks

## Authentication options

You can use either method:

### Option A — environment variable

```bash
export OPENAI_API_KEY="your-real-openai-key"
```

### Option B — Codex local auth file

Create `~/.codex/auth.json`:

```json
{
  "auth_mode": "apikey",
  "OPENAI_API_KEY": "your-real-openai-key"
}
```

## Quick start

### Run the full daily workflow

```bash
bash scripts/run_daily_briefing.sh --date 2026-03-25
```

This command will:

1. run the Codex deep-search step
2. write the evidence file
3. generate the final briefing Markdown
4. generate the stability check
5. generate the compliance check

## Expected outputs

For `--date 2026-03-25`, the workflow writes files like:

- `evidence/codex-deep-search-rerun-2026-03-25.md`
- `output/考公早报_2026-03-25_深度搜索版.md`
- `output/DAILY_STABILITY_CHECK_2026-03-25_深度搜索版.md`
- `output/COMPLIANCE_CHECK_2026-03-25_深度搜索版.md`

## Deep-search contract

The intended retrieval contract is:

- always run Round A + Round B
- run Round C only when needed
- prefer `accepted_primary_48h`
- use `accepted_fallback_14d` only when the primary layer is insufficient
- keep rejected items explicit
- keep execution details auditable
- do not silently downgrade to plain search when deep-search is expected

## Main scripts

### `scripts/run_codex_deep_search.sh`

Portable repo-local deep-search runner.

Example:

```bash
bash scripts/run_codex_deep_search.sh \
  --prompt "你的深度搜索任务" \
  --output "evidence/example.md" \
  --task-name "example-task"
```

### `scripts/run_daily_briefing.sh`

End-to-end daily pipeline.

Example:

```bash
bash scripts/run_daily_briefing.sh --date 2026-03-25
```

## Public sample set included

### Evidence examples

- one cleaned 2026-03-24 example
- one canonical 2026-03-24 full-eight-query example
- one 2026-03-25 deep-search example

### Output examples

- one stable 2026-03-24 example set
- one deep-search 2026-03-25 example set

## Publishing notes

Before pushing publicly:

- review `RELEASE_CHECKLIST.md`
- review `FIRST_COMMIT_PLAN.md`
- review `PUBLISH_READINESS_REPORT_2026-03-25.md`
- confirm that sample evidence/output files are the examples you want to keep public

## License

MIT
