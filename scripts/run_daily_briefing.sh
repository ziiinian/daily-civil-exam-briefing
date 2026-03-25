#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
DATE_ARG=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --date) DATE_ARG="$2"; shift 2 ;;
    *) echo "Unknown flag: $1"; exit 1 ;;
  esac
done

if [[ -z "$DATE_ARG" ]]; then
  DATE_ARG="$(date +%F)"
fi

YEAR="${DATE_ARG:0:4}"
MONTH_RAW="${DATE_ARG:5:2}"
DAY_RAW="${DATE_ARG:8:2}"
MONTH=$((10#$MONTH_RAW))
DAY=$((10#$DAY_RAW))
PREV_DATE=$(python3 - <<PY
from datetime import datetime, timedelta
print((datetime.strptime('${DATE_ARG}','%Y-%m-%d') - timedelta(days=1)).strftime('%Y年%-m月%-d日'))
PY
)

EVIDENCE_PATH="$REPO_DIR/evidence/codex-deep-search-rerun-${DATE_ARG}.md"
OUTPUT_PATH="$REPO_DIR/output/考公早报_${DATE_ARG}_深度搜索版.md"
STABILITY_PATH="$REPO_DIR/output/DAILY_STABILITY_CHECK_${DATE_ARG}_深度搜索版.md"
COMPLIANCE_PATH="$REPO_DIR/output/COMPLIANCE_CHECK_${DATE_ARG}_深度搜索版.md"

PROMPT=$(cat <<EOF
为 daily-civil-exam-briefing 重跑 ${DATE_ARG} 的 deep-search 证据。

只做这件事：用深度搜索执行 8 组查询（必要时补 Round C），把 evidence 按 accepted_primary_48h / accepted_fallback_14d / rejected / query_execution_detail / coverage_summary 结构增量写入指定文件。

规则：
- 只用深度搜索，不要普通 WebSearch。
- 优先最近48小时 accepted_primary_48h。
- primary 不足5时允许 accepted_fallback_14d。
- 仅保留 S/A 级权威源和正文页；若 fallback 依赖摘要补位，必须写“正文未取到”。
- 不编造，不伪造执行记录。

Round A
1. 人民日报 评论员文章 社论 ${YEAR}年${MONTH}月
2. 新华社 时政要闻 政策 ${YEAR}年${MONTH}月${DAY}日
3. 求是网 评论 理论文章 ${YEAR}年${MONTH}月
4. 中国政府网 国务院 最新政策 通知 ${YEAR}年${MONTH}月

Round B
5. 中国 经济政策 高质量发展 改革 民生 ${YEAR}年${MONTH}月
6. 中国 社会治理 基层建设 乡村振兴 ${YEAR}年${MONTH}月
7. 中国 科技创新 数字经济 人工智能 ${YEAR}年${MONTH}月
8. 中国 生态环境 绿色发展 党建廉政 ${YEAR}年${MONTH}月

Round C（仅在 A+B 有效条目不足12时补）
9. 新华社 今天 时政 ${YEAR}年${MONTH}月${DAY}日
10. 中国发展 最新消息 ${PREV_DATE}
EOF
)

bash "$SCRIPT_DIR/run_codex_deep_search.sh" \
  --prompt "$PROMPT" \
  --output "$EVIDENCE_PATH" \
  --task-name "daily-civil-exam-briefing-${DATE_ARG}"

python3 "$REPO_DIR/skill/scripts/generate_briefing_from_evidence.py" \
  --date "$DATE_ARG" \
  --evidence "$EVIDENCE_PATH" \
  --output "$OUTPUT_PATH" \
  --stability-output "$STABILITY_PATH" \
  --compliance-output "$COMPLIANCE_PATH"

echo "[run_daily_briefing] generated:"
echo "- $EVIDENCE_PATH"
echo "- $OUTPUT_PATH"
echo "- $STABILITY_PATH"
echo "- $COMPLIANCE_PATH"
