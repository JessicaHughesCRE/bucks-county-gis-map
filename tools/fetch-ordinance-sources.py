#!/usr/bin/env python3
"""Downloads every zoning ordinance source the map links to, so the permitted-uses charts can be built from them.

Run by the "Fetch ordinance sources" workflow on GitHub, which saves the results on the ordinance-sources branch
(kept apart from the website, so the site stays small). Also saves the county's list of every zoning district
(municipality, code, name, link) as districts.json.

Usage: python3 tools/fetch-ordinance-sources.py OUTPUT_FOLDER
"""
import json, os, re, subprocess, sys, hashlib, urllib.parse

out = sys.argv[1]
os.makedirs(os.path.join(out, 'files'), exist_ok=True)

def curl(url, path):
    r = subprocess.run(['curl', '-sL', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36',
                        '--max-time', '240', '-o', path, '-w', '%{http_code}', url], capture_output=True, text=True)
    return r.stdout.strip()

# 1. Every zoning district in the county's map service.
config = open('county-config.js').read()
svc = re.search(r"mapService:\s*'([^']+)'", config).group(1)
layers = json.loads(subprocess.run(['curl', '-sL', '--max-time', '120', svc + '?f=json'], capture_output=True, text=True).stdout or '{}')
zid = next((l['id'] for l in layers.get('layers', []) if 'Municipal Zoning' in l['name']), None)
districts = []
if zid is not None:
    q = urllib.parse.urlencode({'where': '1=1', 'outFields': 'Municipali,ZoningAbbr,Zoning,GenZoning,Website',
                                'returnGeometry': 'false', 'returnDistinctValues': 'true', 'f': 'json'})
    data = json.loads(subprocess.run(['curl', '-sL', '--max-time', '180', f'{svc}/{zid}/query?{q}'],
                                     capture_output=True, text=True).stdout or '{}')
    districts = sorted({tuple((f['attributes'].get(k) or '').strip() for k in ['Municipali', 'ZoningAbbr', 'Zoning', 'GenZoning', 'Website'])
                        for f in data.get('features', [])})
json.dump([dict(zip(['municipality', 'district', 'name', 'general', 'link'], d)) for d in districts],
          open(os.path.join(out, 'districts.json'), 'w'), indent=1)

# 2. Every link: zoning-links.json plus the county's district links.
urls = {}
for muni, e in json.load(open('zoning-links.json')).items():
    if muni.startswith('_'):
        continue
    cands = [e.get('pdf'), e.get('code'), (e.get('useTable') or {}).get('url')]
    cands += [(v if isinstance(v, str) else v.get('url')) for v in (e.get('districts') or {}).values()]
    for u in cands:
        if u and re.match(r'https?://', u):
            urls.setdefault(u.split('#')[0], set()).add(muni)
for d in districts:
    if re.match(r'https?://', d[4]):
        urls.setdefault(d[4].split('#')[0], set()).add(d[0])

# 3. Download each one. Pages that answer with a "verify you're human" check are listed but not kept.
index = []
for url, munis in sorted(urls.items()):
    path = os.path.join(out, 'files', hashlib.md5(url.encode()).hexdigest()[:12])
    code = curl(url, path)
    body = open(path, 'rb').read() if os.path.exists(path) else b''
    blocked = b'Just a moment' in body[:20000] or b'challenge-platform' in body[:50000]
    if code != '200' or blocked or not body:
        if os.path.exists(path):
            os.remove(path)
        index.append({'url': url, 'municipalities': sorted(munis), 'status': 'blocked' if blocked else 'HTTP ' + (code or 'none')})
        continue
    final = path + ('.pdf' if body.startswith(b'%PDF') else '.html')
    os.rename(path, final)
    index.append({'url': url, 'municipalities': sorted(munis), 'status': 'ok', 'file': 'files/' + os.path.basename(final),
                  'sha256': hashlib.sha256(body).hexdigest(), 'bytes': len(body)})
json.dump(index, open(os.path.join(out, 'index.json'), 'w'), indent=1)
print(sum(1 for i in index if i['status'] == 'ok'), 'of', len(index), 'downloaded')
for i in index:
    print(i['status'], ', '.join(i['municipalities']), i['url'])
