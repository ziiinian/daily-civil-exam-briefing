# daily-civil-exam-briefing【考公时事早报生成】

## 作用

这个 skill 用来生成适用于公务员结构化面试备考的每日时事早报。

它的核心不是“抓一堆链接”，而是把整条链路做成可复现工作流：

1. 用 deep-search 执行固定检索组
2. 形成结构化 evidence
3. 生成稳定 Markdown 早报
4. 同步输出 stability / compliance 审计侧文件

## 适用场景

当用户提出以下需求时使用：

- 考公早报
- 每日时事
- 面试热点
- 公考简报
- 时政采集
- 考公时政
- 面试时事
- 公务员面试热点

也适用于：

- 想把近 48 小时权威时政/政策内容整理成可面试使用的 briefing
- 想把 deep-search 检索结果固化为可审计 evidence
- 想生成带 sidecar 的稳定日报输出

## 默认工作流

1. 使用 deep-search 执行固定查询组
2. 优先保留最近 48 小时的 `accepted_primary_48h`
3. 当 primary 层不足时，再使用 `accepted_fallback_14d`
4. 保留 `rejected` 原因和 `query_execution_detail`
5. 用生成器脚本输出最终 Markdown 文件

## 核心原则

- 默认使用 deep-search，而不是普通 WebSearch
- 优先权威源：人民日报、新华社、求是网、中国政府网及同级权威站点
- 不编造、不伪造执行记录
- 保留 8 个分类板块，不因无内容而删节结构
- evidence、briefing、stability、compliance 之间要保持同源

## 常用命令

### 只生成 briefing

```bash
python3 skill/scripts/generate_briefing_from_evidence.py \
  --date 2026-03-24 \
  --evidence evidence/full-eight-query-rerun-2026-03-24.md \
  --output output/考公早报_2026-03-24_每日稳定版.md
```

### 生成 briefing + stability + compliance

```bash
python3 skill/scripts/generate_briefing_from_evidence.py \
  --date 2026-03-24 \
  --evidence evidence/full-eight-query-rerun-2026-03-24.md \
  --output output/考公早报_2026-03-24_每日稳定版.md \
  --stability-output output/DAILY_STABILITY_CHECK_2026-03-24.md \
  --compliance-output output/COMPLIANCE_CHECK_2026-03-24.md
```

### 跑完整 deep-search 日报流程（仓库级）

```bash
bash scripts/run_daily_briefing.sh --date 2026-03-25
```

## 输出物

一次完整运行通常会得到：

- `evidence/codex-deep-search-rerun-YYYY-MM-DD.md`
- `output/考公早报_YYYY-MM-DD_深度搜索版.md`
- `output/DAILY_STABILITY_CHECK_YYYY-MM-DD_深度搜索版.md`
- `output/COMPLIANCE_CHECK_YYYY-MM-DD_深度搜索版.md`

## 审核重点

运行结束后重点检查：

- 是否真的执行了 8 组固定检索
- evidence 是否包含 `accepted / rejected / query_execution_detail / coverage_summary`
- 是否保留 8 个分类板块
- 是否每条都带来源
- 是否生成了 stability / compliance sidecar
- 是否没有 silently 降级到普通搜索

## 仓库内参考文件

- `skill/SKILL.md`：主工作流说明
- `skill/references/deep-search-prompt-daily-stable.md`：深度搜索提示词参考
- `skill/references/output-template.md`：最终 Markdown 输出结构
- `skill/scripts/generate_briefing_from_evidence.py`：确定性生成器
- `scripts/run_codex_deep_search.sh`：仓库级 deep-search runner
- `scripts/run_daily_briefing.sh`：仓库级一键流程入口
