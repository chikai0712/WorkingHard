#!/usr/bin/env python3
"""結構化 CVE 來源：CISA KEV + NVD（Critical 或命中產品清單）。

輸出與 news_pipeline.fetch() 相同格式的 item 字典，供 collect() 併入 groups。
任何來源失敗都只跳過該來源、回傳空清單，不影響每日新聞發送。
"""
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

# 想持續追蹤的產品關鍵字（小寫）。命中這些且 CVSS>=NVD_WATCH_MIN 的 NVD CVE 都會通知。
# 請把你機房/對外服務實際使用的產品加進來（例如 fortinet、vmware、cisco、paloalto…）。
WATCHLIST = [
    'gitlab', 'greenbone', 'openvas', 'slack',
]

UA = {'User-Agent': 'Mozilla/5.0 (compatible; CVE-Monitor/1.0)'}
KEV_URL = 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json'
NVD_URL = 'https://services.nvd.nist.gov/rest/json/cves/2.0'
NVD_LINK = 'https://nvd.nist.gov/vuln/detail/'
KEV_WINDOW_DAYS = 3     # 只收最近幾天新列入 KEV 的項目
NVD_WINDOW_HOURS = 24   # 只收最近幾小時發布的 NVD CVE
NVD_GLOBAL_MIN = 9.0    # 全域：CVSS>=此值才收（Critical）
NVD_WATCH_MIN = 7.0     # 命中產品清單：CVSS>=此值才收
NVD_MAX_ITEMS = 25      # 單次最多收幾筆 NVD，避免灌爆每日摘要


def _get_json(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode('utf-8', 'replace'))


def cisa_kev_items():
    try:
        data = _get_json(KEV_URL, 30)
    except Exception as exc:
        print('⚠️ CISA KEV 取得失敗:', exc, file=sys.stderr)
        return []
    cutoff = (datetime.now(timezone.utc) - timedelta(days=KEV_WINDOW_DAYS)).date()
    items = []
    for v in data.get('vulnerabilities', []):
        added = v.get('dateAdded', '')
        try:
            when = datetime.fromisoformat(added).date()
        except ValueError:
            continue
        if when < cutoff:
            continue
        cve = v.get('cveID', 'N/A')
        name = v.get('vulnerabilityName', '')
        vendor = v.get('vendorProject', '')
        product = v.get('product', '')
        desc = ('【CISA KEV｜已遭實際利用】%s %s。%s 建議處置：%s（期限 %s）' % (
            vendor, product, v.get('shortDescription', ''),
            v.get('requiredAction', ''), v.get('dueDate', 'N/A')))
        items.append({'source': 'CISA KEV', 'title': '%s｜%s' % (cve, name),
                      'published': added, 'link': NVD_LINK + cve,
                      'description': desc[:3000]})
    return items


def _nvd_score(metrics):
    for key in ('cvssMetricV31', 'cvssMetricV30', 'cvssMetricV2'):
        arr = metrics.get(key)
        if arr:
            data = arr[0].get('cvssData', {})
            score = data.get('baseScore')
            sev = arr[0].get('baseSeverity') or data.get('baseSeverity', '')
            if score is not None:
                return float(score), sev
    return None, ''


def _nvd_text(cve):
    parts = [d.get('value', '') for d in cve.get('descriptions', []) if d.get('lang') == 'en']
    cpes = []
    for conf in cve.get('configurations', []):
        for node in conf.get('nodes', []):
            for m in node.get('cpeMatch', []):
                cpes.append(m.get('criteria', ''))
    return ' '.join(parts), ' '.join(cpes).lower()


def nvd_items():
    now = datetime.now(timezone.utc)
    start = (now - timedelta(hours=NVD_WINDOW_HOURS)).strftime('%Y-%m-%dT%H:%M:%S.000')
    end = now.strftime('%Y-%m-%dT%H:%M:%S.000')
    url = '%s?pubStartDate=%s&pubEndDate=%s&resultsPerPage=2000&noRejected' % (NVD_URL, start, end)
    try:
        data = _get_json(url, 40)
    except Exception as exc:
        print('⚠️ NVD 取得失敗:', exc, file=sys.stderr)
        return []
    items = []
    for entry in data.get('vulnerabilities', []):
        cve = entry.get('cve', {})
        cid = cve.get('id', '')
        if not cid:
            continue
        score, sev = _nvd_score(cve.get('metrics', {}))
        if score is None:
            continue
        text, cpes = _nvd_text(cve)
        hay = (text + ' ' + cpes).lower()
        hit = next((w for w in WATCHLIST if w in hay), None)
        keep = score >= NVD_GLOBAL_MIN or (hit and score >= NVD_WATCH_MIN)
        if not keep:
            continue
        tag = ('命中 ' + hit) if hit else '全域'
        items.append({'source': 'NVD', 'title': '%s（CVSS %g %s）' % (cid, score, sev),
                      'published': cve.get('published', ''),
                      'link': NVD_LINK + cid,
                      'description': '【NVD %s｜CVSS %g %s】%s' % (tag, score, sev, text[:2600]),
                      '_score': score})
    items.sort(key=lambda x: x['_score'], reverse=True)
    for it in items:
        it.pop('_score', None)
    return items[:NVD_MAX_ITEMS]


def cve_groups():
    """回傳 list of groups（每個 group 是 item 清單），供 collect() 併入 groups。"""
    return [cisa_kev_items(), nvd_items()]


if __name__ == '__main__':
    g = cve_groups()
    print('CISA KEV:', len(g[0]), '  NVD:', len(g[1]))
    for it in (g[0] + g[1])[:5]:
        print('-', it['source'], it['title'])
