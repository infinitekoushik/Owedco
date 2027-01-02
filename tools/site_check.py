"""Weekly freshness check. It reports; it never edits tax content."""
import re,glob,json,hashlib,datetime,pathlib,urllib.request
pages={f:open(f,encoding='utf-8').read() for f in glob.glob('**/*.html',recursive=True)}
issues=[]
year=datetime.date.today().year
for f,s in pages.items():
    for m in re.finditer(r'<(title|h1)[^>]*>(.*?)</\1>',s,re.S):
        if any(int(y)<year for y in re.findall(r'\b20\d\d\b',m[2])):
            issues.append(f'Old year in heading: {f}: {m[2].strip()[:90]}')
    for link in re.findall(r'href="(/[^"#?]*)',s):
        p=link.strip('/')
        if p and not any(pathlib.Path(c).exists() for c in (p,p+'.html',p+'/index.html')):
            issues.append(f'Broken internal link: {f} -> {link}')
state=pathlib.Path('tools/source_hashes.json')
old=json.loads(state.read_text()) if state.exists() else {}
new={}
sources=sorted({u for s in pages.values() for u in re.findall(r'href="(https://[^"]+)',s)
    if re.match(r'https://[^/]*(\.gov|\.us|azcommerce\.com)(/|$)',u)})
for u in sources:
    try:
        req=urllib.request.Request(u.replace('&amp;','&'),headers={'User-Agent':'Mozilla/5.0 OwedCoCheck'})
        raw=urllib.request.urlopen(req,timeout=30).read().decode('utf-8','ignore')
        text=' '.join(re.sub(r'<(script|style).*?</\1>|<[^>]+>',' ',raw,flags=re.S).split())
        new[u]=hashlib.sha256(text.encode()).hexdigest()
        if u in old and old[u]!=new[u]: issues.append(f'Official source changed, review: {u}')
    except Exception as e:
        new[u]=old.get(u,'')
        issues.append(f'Could not open source: {u} ({e})')
state.write_text(json.dumps(new,indent=1))
for c in json.loads(pathlib.Path('tools/claims.json').read_text()):
    age=(datetime.date.today()-datetime.date.fromisoformat(c['checked'])).days
    if age>180: issues.append(f"Recheck ({age} days old): {c['claim']} -> {c['source']}")
    try:
        req=urllib.request.Request(c['source'],headers={'User-Agent':'Mozilla/5.0 OwedCoCheck'})
        r=urllib.request.urlopen(req,timeout=30)
        if 'pdf' in r.headers.get('Content-Type',''):
            issues.append(f"Check PDF by hand: {c['claim']} -> {c['source']}") if age>90 else None
            continue
        body=' '.join(r.read().decode('utf-8','ignore').split())
        for w in c['must_contain']:
            if w.lower() not in body.lower(): issues.append(f"Text '{w}' not found: {c['claim']} -> {c['source']}")
    except Exception as e:
        issues.append(f"Could not verify: {c['claim']} ({e})")
report='\n'.join(f'- [ ] {i}' for i in sorted(set(issues))) or 'No issues found.'
pathlib.Path('site-report.md').write_text(report)
print(report)
