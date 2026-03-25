#!/usr/bin/env python3
import argparse, json, os, re
from datetime import datetime
from difflib import SequenceMatcher
from urllib.parse import urlparse

CATEGORIES = [
    "经济发展与高质量发展","乡村振兴与城乡融合","科技创新与数字中国","社会治理与基层建设",
    "民生保障与公共服务","生态文明与绿色发展","党建廉政与干部作风","国际形势与对外开放",
]
TYPE_PRIORITY = {"top_leader_speech":130,"premier_speech":122,"leader_speech":108,"central_policy":80,"commentary":60,"ministry_policy":40,"local_practice":20,"other":10}
AUTHORITY_PRIORITY = {"central_top":100,"central_official":90,"ministry":80,"local_official":60,"media_other":40}
TIER_PRIORITY = {"primary_48h":100,"fallback_14d":60,"fallback_7d":60,"manual_patch":10,"":0}
WINDOW_TIER_ALIASES = {"primary_48h":"primary_48h","fallback_14d":"fallback_14d","fallback_7d":"fallback_14d","manual_patch":"manual_patch","":""}
SOURCE_TIER_PRIORITY = {"S":100,"A":70,"B":40,"":0}
CATEGORY_HINTS = {
    "经济发展与高质量发展":["经济","发展","产业","新质生产力","投资","规划","消费","贸易","工程项目","论坛","营商环境"],
    "乡村振兴与城乡融合":["乡村","三农","农业","农民","县域","城乡","农村"],
    "科技创新与数字中国":["科技","创新","数字","人工智能","ai","数据","算力","专利","科研","数智化","机器人"],
    "社会治理与基层建设":["治理","基层","社区","网格","调解","法治","消防","社会秩序","雄安"],
    "民生保障与公共服务":["民生","就业","教育","医疗","养老","住房","儿童","价格","公共服务","友好建设","健康中国"],
    "生态文明与绿色发展":["生态","绿色","环境","碳","节能","减排","低碳"],
    "党建廉政与干部作风":["党建","廉政","巡视","巡察","干部","作风","政绩观","从严治党"],
    "国际形势与对外开放":["国际","开放","外贸","涉外","一带一路","合作","联合国","外交","澜湄","博鳌"],
}
FORCED_CATEGORY_RULES=[("儿童友好","民生保障与公共服务"),("成品油价格","民生保障与公共服务"),("健康中国","科技创新与数字中国"),("博鳌","国际形势与对外开放"),("联合国","国际形势与对外开放"),("外交部","国际形势与对外开放"),("工程项目","经济发展与高质量发展"),("雄安","社会治理与基层建设")]
TYPE_TEMPLATES=[
    "【综合分析】关于{topic}的意义、难点及落实路径",
    "【综合分析】如何看待{topic}反映出的治理趋势",
    "【计划组织】如何围绕{topic}组织一次政策宣传或落实行动",
    "【应急应变】若在推进{topic}过程中遇到群众质疑，应如何处理",
    "【人际沟通】在落实{topic}时，如何协调部门与基层执行关系",
]
DOMAIN_SOURCE_HINTS={"people.com.cn":["人民网","人民日报"],"news.cn":["新华网","新华社"],"xinhuanet.com":["新华网","新华社"],"qstheory.cn":["求是"],"gov.cn":["中国政府网","国务院"],"ndrc.gov.cn":["国家发展改革委"],"mfa.gov.cn":["外交部"],"mee.gov.cn":["生态环境部"],"moa.gov.cn":["农业农村部"],"ccdi.gov.cn":["中央纪委"],"cctv.com":["央视","央视新闻"],"news.cctv.com":["央视","央视新闻"],"chinanews.com.cn":["中国新闻网"],"gmw.cn":["光明网"],"ce.cn":["经济日报"],"legaldaily.com.cn":["法治日报"]}

def sentence_clip(text,max_len=36):
    text=text.strip()
    if len(text)<=max_len:return text
    for sep in '。！？；;，,：:':
        idx=text.find(sep)
        if 0<idx+1<=max_len+10:return text[:idx+1].strip()
    return text[:max_len].rstrip('，,；;：: ')

def clean_title(title):
    t=title.strip();t=re.sub(r'^(新华社消息[丨｜|:：\-]*)','',t);t=re.sub(r'^(高层论坛\d+丨)','',t);t=t.strip('“”"\'\' ')
    if '，' in t and len(t.split('，',1)[0])<=10:t=t.split('，',1)[1]
    if '。' in t:t=t.split('。',1)[0]
    return t.strip()

def short_title(title,max_len=18):
    t=clean_title(title)
    if len(t)<=max_len:return t
    for sep in ['。','！','？','；','：','，']:
        idx=t.find(sep)
        if 0<idx<=max_len+10:return t[:idx].strip('，。；： ')
    for b in ['年会','讲话','论坛','建设','发展','意见','措施','会议','报告']:
        idx=t.find(b)
        if idx>0:
            cand=t[:idx+len(b)]
            if len(cand)<=max_len+10:return cand.strip('，。；： ')
    return t[:max_len].rstrip('，。；： ')

def short_quote(text,max_len=15):
    t=text.strip().strip('“”"')
    for sep in ['。','；','！','？','，','：']:
        idx=t.find(sep)
        if 0<idx<=max_len+4:return t[:idx].strip()
    return t[:max_len].rstrip('，。；： ')

def parse_date(date_str):
    return None if date_str=='日期未知' else datetime.strptime(date_str,'%Y-%m-%d')

def normalize_window_tier(value):
    key=(value or '').strip()
    return WINDOW_TIER_ALIASES.get(key,key)

def normalize_item(item):
    data=dict(item)
    data['window_tier']=normalize_window_tier(data.get('window_tier',''))
    data['source_tier']=(data.get('source_tier') or '').strip()
    data['confidence']=(data.get('confidence') or 'medium').strip()
    data['type']=data.get('type') or ''
    data['authority']=data.get('authority') or ''
    data['category_hint']=data.get('category_hint') or ''
    data['quote']=data.get('quote') or ''
    keywords=data.get('keywords') or []
    if isinstance(keywords,str):
        keywords=[x.strip() for x in keywords.split(',') if x.strip()]
    data['keywords']=keywords
    return data

def classify(text,category_hint=''):
    if category_hint in CATEGORIES:return category_hint
    for needle,cat in FORCED_CATEGORY_RULES:
        if needle in text:return cat
    low=text.lower();scores={cat:sum(1 for h in hints if h.lower() in low) for cat,hints in CATEGORY_HINTS.items()}
    best=max(scores,key=scores.get)
    return best if scores[best]>0 else '社会治理与基层建设'

def domain_matches_source(source,url):
    host=urlparse(url).netloc.lower()
    for domain,hints in DOMAIN_SOURCE_HINTS.items():
        if domain in host:return any(h in source for h in hints)
    return True

def low_confidence(item):
    return item.get('confidence')=='low' or not domain_matches_source(item.get('source',''),item.get('url',''))

def authority_score(item):
    base=AUTHORITY_PRIORITY.get(item.get('authority') or '',50)
    if low_confidence(item):base-=20
    return base + SOURCE_TIER_PRIORITY.get(item.get('source_tier') or '',0)

def priority_score(item):
    return TYPE_PRIORITY.get(item.get('type') or 'other',10)

def freshness_score(date_str,run_date):
    d=parse_date(date_str)
    if not d:return 0
    target=datetime.strptime(run_date,'%Y-%m-%d')
    return max(0,14-abs((target-d).days))

def dedupe_key(title):
    text=clean_title(title);text=re.sub(r"[丨|｜:：—\-（）()【】“”‘’\s]",'',text);return text.lower()

def similar(a,b):
    ak,bk=dedupe_key(a),dedupe_key(b)
    if not ak or not bk:return False
    if ak in bk or bk in ak:return True
    return SequenceMatcher(None,ak,bk).ratio()>=0.72

def parse_markdown_evidence(md):
    items=[];section=''
    for line in md.splitlines():
        stripped=line.strip()
        if stripped.startswith('## '):
            if 'accepted_primary_48h' in stripped: section='primary_48h'
            elif 'accepted_fallback_14d' in stripped or 'accepted_fallback_7d' in stripped: section='fallback_14d'
            elif 'manual_patch' in stripped: section='manual_patch'
            else: section=''
            continue
        if section not in {'primary_48h','fallback_14d','manual_patch'} or not stripped.startswith('- '):
            continue
        parts=[p.strip() for p in stripped[2:].split('｜')]
        if len(parts)<5:
            continue
        title,source,date,url=parts[:4]
        if not re.match(r'^(\d{4}-\d{2}-\d{2}|日期未知)$',date):
            continue
        if not re.match(r'^https?://\S+$',url):
            continue
        summary=parts[4]
        item={"title":title,"source":source,"date":date,"url":url,"summary":summary,"source_tier":"","window_tier":section,"confidence":"medium","type":"","authority":"","category_hint":"","quote":"","keywords":[]}
        for extra in parts[5:]:
            if '=' not in extra:
                item['summary'] += f'｜{extra}'
                continue
            key,value=extra.split('=',1)
            key=key.strip();value=value.strip()
            if key=='source_tier' and value in SOURCE_TIER_PRIORITY:
                item['source_tier']=value
            elif key=='window_tier':
                item['window_tier']=normalize_window_tier(value or section)
            elif key=='confidence' and value in {'high','medium','low'}:
                item['confidence']=value
            elif key=='type':
                item['type']=value
            elif key=='authority':
                item['authority']=value
            elif key=='category_hint':
                item['category_hint']=value
            elif key=='quote':
                item['quote']=value
            elif key=='keywords':
                item['keywords']=[x.strip() for x in value.split(',') if x.strip()]
            else:
                item['summary'] += f'｜{extra}'
        items.append(normalize_item(item))
    return items

def empty_report_meta():
    return {"rejected":[],"coverage_summary":{},"query_execution_detail":[]}

def parse_markdown_report_meta(md):
    meta=empty_report_meta();section=''
    for line in md.splitlines():
        stripped=line.strip()
        if stripped.startswith('## '):
            if 'query_execution_detail' in stripped: section='query_execution_detail'
            elif 'rejected' in stripped: section='rejected'
            elif 'coverage_summary' in stripped: section='coverage_summary'
            else: section=''
            continue
        if not stripped.startswith('- '):
            continue
        body=stripped[2:].strip()
        if body=='无':
            continue
        if section=='query_execution_detail':
            parts=[p.strip() for p in body.split('｜')]
            if len(parts)<2:
                continue
            entry={"query_id":parts[0],"label":parts[1],"executed":"unknown","accepted":"","note":""}
            for extra in parts[2:]:
                if '=' not in extra:
                    entry['note'] = (entry['note'] + '｜' + extra).strip('｜') if entry['note'] else extra
                    continue
                key,value=extra.split('=',1)
                key=key.strip();value=value.strip()
                if key in {'executed','status'}:
                    low=value.lower()
                    entry['executed']=low if low in {'yes','no','unknown'} else 'unknown'
                elif key=='accepted':
                    entry['accepted']=value
                elif key=='note':
                    entry['note']=value
            meta['query_execution_detail'].append(entry)
        elif section=='rejected':
            m=re.match(r'^(.*?)｜原因[:：]\s*(.+)$',body)
            if not m:
                continue
            left,reason=m.groups()
            parts=[p.strip() for p in left.split('｜')]
            if len(parts)<5:
                continue
            title,source,date,url,summary=parts[:5]
            meta['rejected'].append({"title":title,"source":source,"date":date,"url":url,"summary":summary,"reason":reason.strip()})
        elif section=='coverage_summary':
            if ':' not in body:
                continue
            key,value=body.split(':',1)
            meta['coverage_summary'][key.strip()]=value.strip()
    return meta

def parse_evidence(path):
    if path.lower().endswith('.json'):
        with open(path,'r',encoding='utf-8') as f:return [normalize_item(x) for x in json.load(f)]
    with open(path,'r',encoding='utf-8') as f:return parse_markdown_evidence(f.read())

def parse_report_meta(path):
    if path.lower().endswith('.json'):
        return empty_report_meta()
    with open(path,'r',encoding='utf-8') as f:return parse_markdown_report_meta(f.read())

def dedupe_items(items,run_date):
    kept=[]
    for item in items:
        replaced=False
        for i,existing in enumerate(kept):
            if similar(item['title'],existing['title']):
                item_score=priority_score(item)+authority_score(item)+freshness_score(item['date'],run_date)+TIER_PRIORITY.get(item.get('window_tier',''),0)
                existing_score=priority_score(existing)+authority_score(existing)+freshness_score(existing['date'],run_date)+TIER_PRIORITY.get(existing.get('window_tier',''),0)
                if item_score>existing_score:kept[i]=item
                replaced=True;break
        if not replaced:kept.append(item)
    return kept

def rank_items(items,run_date):
    return sorted(items,key=lambda x:(TIER_PRIORITY.get(x.get('window_tier',''),0),priority_score(x),authority_score(x),freshness_score(x['date'],run_date)),reverse=True)

def stability_counts(raw_items):
    primary_count=sum(1 for x in raw_items if normalize_window_tier(x.get('window_tier',''))=='primary_48h')
    fallback_count=sum(1 for x in raw_items if normalize_window_tier(x.get('window_tier',''))=='fallback_14d')
    total_count=primary_count+fallback_count
    return {"primary_48h_count":primary_count,"fallback_14d_count":fallback_count,"total_count":total_count,"pass_fail":"PASS" if total_count>=5 else "FAIL"}

def build_stability_check(date_str,raw_items):
    counts=stability_counts(raw_items)
    lines=[
        f"# DAILY_STABILITY_CHECK_{date_str}",
        "",
        f"- primary_48h_count: {counts['primary_48h_count']}",
        f"- fallback_14d_count: {counts['fallback_14d_count']}",
        f"- total_count: {counts['total_count']}",
        f"- PASS/FAIL: {counts['pass_fail']}",
        "",
    ]
    return '\n'.join(lines)

def compliance_counts(raw_items,report_meta):
    stable=stability_counts(raw_items)
    rejected=report_meta.get('rejected',[])
    coverage=report_meta.get('coverage_summary',{})
    query_details=report_meta.get('query_execution_detail',[])
    explicit_out_of_window=sum(1 for x in rejected if '超窗' in x.get('reason',''))
    out_of_window_total=stable['fallback_14d_count'] + explicit_out_of_window
    normalized_query_details=[]
    for entry in query_details:
        status=(entry.get('executed') or 'unknown').strip().lower()
        if status not in {'yes','no','unknown'}:
            status='unknown'
        normalized_query_details.append({
            'query_id': entry.get('query_id',''),
            'label': entry.get('label',''),
            'executed': status,
            'accepted': entry.get('accepted',''),
            'note': entry.get('note',''),
        })
    if normalized_query_details:
        all_8='yes' if len(normalized_query_details) >= 8 and all(x['executed']=='yes' for x in normalized_query_details[:8]) else 'no'
    else:
        all_8=(coverage.get('all_8_queries_executed') or '').strip().lower()
        if all_8 not in {'yes','no'}:
            all_8='unknown'
        normalized_query_details=[{'query_id':str(i),'label':'','executed':all_8,'accepted':'','note':''} for i in range(1,9)]
    primary_count=stable['primary_48h_count']
    meets_15_25='yes' if 15 <= primary_count <= 25 else 'no'
    final='PASS' if all_8=='yes' and meets_15_25=='yes' else 'FAIL'
    return {"primary_48h_count":primary_count,"out_of_window_count":out_of_window_total,"all_8_queries_executed":all_8,"meets_15_25":meets_15_25,"final":final,"query_execution_detail":normalized_query_details}


def build_compliance_check(date_str,raw_items,report_meta):
    counts=compliance_counts(raw_items,report_meta)
    lines=[
        f"# COMPLIANCE_CHECK_{date_str}",
        "",
        f"1. 48小时内条目数：{counts['primary_48h_count']}",
        f"2. 超窗条目数：{counts['out_of_window_count']}",
        "3. 8组检索是否全部执行：",
    ]
    for item in counts['query_execution_detail'][:8]:
        suffix=f"｜{item['label']}" if item['label'] else ''
        if item.get('accepted'):
            suffix += f"｜accepted={item['accepted']}"
        if item.get('note'):
            suffix += f"｜{item['note']}"
        lines.append(f"- {item['query_id']} {item['executed']}{suffix}")
    lines.extend([
        f"4. 是否满足15-25目标：{counts['meets_15_25']}",
        f"5. 最终结论：{counts['final']}",
        "",
    ])
    return '\n'.join(lines)

def write_text(path,content):
    out_dir=os.path.dirname(path)
    if out_dir: os.makedirs(out_dir,exist_ok=True)
    with open(path,'w',encoding='utf-8') as f:f.write(content)

def build_brief(date_str,collected_at,raw_items):
    items=dedupe_items(raw_items,date_str)
    primary=[x for x in items if x.get('window_tier')=='primary_48h']
    fallback=[x for x in items if x.get('window_tier')=='fallback_14d']
    manual=[x for x in items if x.get('window_tier')=='manual_patch']
    primary=rank_items(primary,date_str);fallback=rank_items(fallback,date_str);manual=rank_items(manual,date_str)
    top5=(primary+fallback)[:5]
    grouped={c:[] for c in CATEGORIES}
    for item in primary+fallback:
        cat=classify(' '.join([item.get('title',''),item.get('summary',''),item.get('source','')]),item.get('category_hint',''))
        grouped[cat].append(item)
    for cat in CATEGORIES: grouped[cat]=rank_items(grouped[cat],date_str)
    lines=[];dt=datetime.strptime(date_str,'%Y-%m-%d')
    lines.append(f"# 考公时事早报 | {dt.year}年{dt.month:02d}月{dt.day:02d}日");lines.append('');lines.append('> 本早报聚焦公务员结构化面试高频考点，每日更新。');lines.append('');lines.append('---');lines.append('');lines.append('## 今日要闻 TOP5');lines.append('')
    if top5:
        for i,item in enumerate(top5,1):
            label='当日新增' if item.get('window_tier')=='primary_48h' else '延伸参考'
            lines.append(f"{i}. **【{short_title(item['title'])}】** {sentence_clip(item['summary'],46)}（来源：{item['source']}｜[{label}]）")
    else:
        for i in range(1,6): lines.append(f"{i}. **【暂无合格条目】** 近48小时内未检出满足规则的权威信息（来源：系统检索）")
    lines.append('');lines.append('---');lines.append('');lines.append('## 当日新增（近48小时）');lines.append('')
    if primary:
        for item in primary: lines.append(f"- {clean_title(item['title'])}｜{item['source']}｜{item['date']}｜{item['url']}｜{sentence_clip(item['summary'],56)}")
    else: lines.append('- 当日新增不足，已启用近14天延伸参考兜底')
    lines.append('')
    if len(primary)<5:
        lines.append('## 延伸参考（近14天，若触发）');lines.append('')
        if fallback:
            for item in fallback: lines.append(f"- {clean_title(item['title'])}｜{item['source']}｜{item['date']}｜{item['url']}｜{sentence_clip(item['summary'],56)}")
        else: lines.append('- 当日暂无可用延伸参考')
        lines.append('')
    if len(primary)+len(fallback)<5:
        lines.append('## 人工补录建议');lines.append('')
        if manual:
            for item in manual: lines.append(f"- {clean_title(item['title'])}｜{item['source']}｜{item['date']}｜{item['url']}｜{sentence_clip(item['summary'],56)}")
        else: lines.append('- 当前未形成可自动补录建议')
        lines.append('')
    if len(primary)<15:
        lines.append('## 未达标项');lines.append('');lines.append('- 条目数不足15，原因：当前窗口权威源新增不足/抓取受限。');lines.append('');lines.append('---');lines.append('')
    lines.append('## 分类热点详情');lines.append('')
    nums='一二三四五六七八'
    for idx,cat in enumerate(CATEGORIES):
        lines.append(f"### {nums[idx]}、{cat}")
        bucket=grouped[cat][:3]
        if bucket:
            for j,item in enumerate(bucket,1): lines.append(f"- **要点{j}**：{clean_title(item['title'])}。{sentence_clip(item['summary'],56)}（来源：{item['source']}）")
        else: lines.append('- 当日暂无重点更新')
        lines.append('')
    lines.append('---');lines.append('');lines.append('## 面试考点提示');lines.append('')
    topics=[clean_title(x['title']) for x in top5] or ['近期权威时政信息偏少情况下如何保持政策敏感度']
    while len(topics)<5: topics.append(topics[-1])
    for i,tpl in enumerate(TYPE_TEMPLATES,1): lines.append(f"{i}. {tpl.format(topic=topics[i-1])}")
    lines.append('');lines.append('---');lines.append('');lines.append('## 备考金句');lines.append('')
    if top5:
        for item in top5[:2]:
            q=item.get('quote') or item.get('summary')
            lines.append(f'"{short_quote(q)}" —— {item["source"]}')
    else:
        lines.append('"把准政策方向" —— 系统整理');lines.append('"坚持问题导向" —— 系统整理')
    lines.append('');lines.append('---');lines.append('');lines.append(f"> 采集时间：{collected_at}");lines.append('> 数据来源：人民日报、新华社、求是网、中国政府网');lines.append('> 免责声明：本早报由 AI 辅助生成，仅供学习参考，请以官方原文为准。')
    return '\n'.join(lines)+'\n'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--date',required=True);ap.add_argument('--evidence',required=True);ap.add_argument('--output',required=True);ap.add_argument('--stability-output');ap.add_argument('--compliance-output');args=ap.parse_args()
    items=parse_evidence(args.evidence)
    report_meta=parse_report_meta(args.evidence)
    out=build_brief(args.date,datetime.now().strftime('%Y-%m-%d %H:%M'),items)
    write_text(args.output,out)
    print(f"wrote {args.output} with {len(items)} raw evidence items")
    if args.stability_output:
        stability=build_stability_check(args.date,items)
        write_text(args.stability_output,stability)
        print(f"wrote {args.stability_output} from parsed evidence counts")
    if args.compliance_output:
        compliance=build_compliance_check(args.date,items,report_meta)
        write_text(args.compliance_output,compliance)
        print(f"wrote {args.compliance_output} from parsed evidence + report metadata")

if __name__=='__main__':
    main()
