# Summarize D:\Ai Video Edit\_claude\analytics\latest.json (staged) into a ranked table.
import json, re, sys
d = json.load(open(sys.argv[1]))
def num(s):
    if s is None: return None
    s = str(s).replace(',', '').strip()
    m = re.match(r'([\d.]+)\s*([KkMm]?)', s)
    if not m: return None
    v = float(m.group(1)); return v * (1000 if m.group(2) in 'Kk' and m.group(2) else 1) * (1e6 if m.group(2) in 'Mm' and m.group(2) else 1)
def after(raw, label):
    m = re.search(label + r'\s*\n\s*([^\n]+)', raw or ''); return m.group(1).strip() if m else None
def likes(raw):
    m = re.search(r'Likes\s*\n\s*Since published\s*\n\s*([\d,.KkM]+)', raw or ''); return m.group(1) if m else None
for ch, c in d['channels'].items():
    rows = []
    for v in c['videos']:
        if not v.get('raw'): continue
        views = num(after(v['raw'], 'Views')); wt = num(after(v['raw'], r'Watch time \(hours\)'))
        avd = round(wt * 3600 / views, 1) if views and wt else None
        stay = num(v.get('stayed_to_watch'))
        rows.append((views or 0, v['title'], stay, avd, likes(v['raw']), after(v['raw'], 'Subscribers'), v['id']))
    rows.sort(reverse=True)
    print(f"\n== {c['name']} ({len(rows)} published analysed)")
    print('views | stayed% | avd s | likes | subs | title')
    for r in rows: print(f"{int(r[0]):>6} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[1][:60]}")
