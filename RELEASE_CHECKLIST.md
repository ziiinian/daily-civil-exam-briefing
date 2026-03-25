# RELEASE_CHECKLIST

Use this checklist before publishing the repository to GitHub.

## Public repo goals

- A new user can understand the project from `README.md`
- A new user can run the deep-search workflow without relying on personal machine paths
- The repository contains a small set of representative examples
- No private paths, tokens, or personal operational notes are exposed

## Must-check items

- [ ] `README.md` explains the workflow, requirements, and commands clearly
- [ ] `.env.example` contains only placeholders, never real secrets
- [ ] No real API keys or hook tokens appear in tracked files
- [ ] No `/Users/<name>/...` local machine paths remain in public docs
- [ ] No `~/.openclaw/...` private workspace assumptions remain in required public workflow files
- [ ] `scripts/run_codex_deep_search.sh` works with standard Codex CLI + env/auth file
- [ ] `scripts/run_daily_briefing.sh` generates evidence + briefing + sidecars
- [ ] `skill/SKILL.md` and `skill/references/*` match the deep-search-first workflow
- [ ] `evidence/` only keeps public-friendly sample evidence
- [ ] `output/` only keeps public-friendly sample outputs
- [ ] `private-archive/` is ignored by git

## Suggested public sample set

### evidence/
- one canonical 2026-03-24 example
- one canonical 2026-03-25 deep-search example

### output/
- one generated briefing example
- one matching stability check
- one matching compliance check

## Final git checks

```bash
git status --short
rg -n "/Users/|~/.openclaw|OPENAI_API_KEY|botToken|apiKey|hooks.token|Authorization: Bearer" .
```

## Notes

This repository is intended to be a reusable open-source workflow package, not a dump of every temporary debugging artifact produced during development.
