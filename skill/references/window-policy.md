# Window Policy

## Goal

Avoid wasting deep-search budget on the same narrow time window when repeated runs already proved that high-authority sources have no qualifying new material.

## Rule

For a fixed daily run window (last 48 hours relative to run time):

- If the first deep-search pass finds enough verified evidence, continue normally.
- If the first pass leaves some categories empty, run one targeted deep-search pass for the missing categories only.
- If the second targeted pass still returns no qualifying evidence for those categories, STOP retrying the same window.

## What to do after two empty passes

- Keep the empty categories in the Markdown output.
- Write `当日暂无重点更新` for those categories.
- In the run note, state that:
  - two deep-search passes were attempted;
  - the current 48-hour window did not contain verifiable high-authority material for those categories;
  - further retries in the same window were skipped to avoid wasted search budget.

## When to retry again

Retry only when at least one of these changes:

1. the clock moves into a new effective 48-hour window;
2. the user explicitly asks for a wider time window;
3. the allowed source set changes;
4. the search strategy changes materially.

## Cron behavior

Daily automated runs should follow the same rule:

- one broad deep-search pass;
- one targeted missing-bucket deep-search pass if needed;
- no third retry in the same window.
