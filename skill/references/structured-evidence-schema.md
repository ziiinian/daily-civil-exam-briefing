# Structured Evidence Schema

用于提升 TOP5 排序、金句摘取、分类稳定性。

## 推荐字段

每条 evidence 建议包含以下字段：

```json
{
  "title": "string",
  "source": "string",
  "date": "YYYY-MM-DD",
  "url": "https://...",
  "summary": "string",
  "type": "leader_speech | central_policy | commentary | ministry_policy | local_practice | other",
  "authority": "central_top | central_official | ministry | local_official | media_other",
  "category_hint": "8分类之一",
  "quote": "可直接用于备考金句的短句",
  "keywords": ["string", "string"]
}
```

## 字段用途

- `type`：用于 TOP5 重要性排序
- `authority`：用于权威度排序
- `category_hint`：优先于关键词猜分类
- `quote`：优先用于“备考金句”
- `keywords`：辅助去重与分类

## 当前兼容策略

生成脚本同时支持：
1. 旧版 Markdown evidence 列表
2. 新版 JSON structured evidence

若提供 JSON，则优先使用 JSON 字段；若无，则回退到旧版推断逻辑。
