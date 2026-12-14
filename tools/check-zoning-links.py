#!/usr/bin/env python3
"""Checks every web address in zoning-links.json.

For each link it reports whether it still opens, and for PDFs whether every page
number the map links to is inside the PDF. eCode360 and American Legal show
automated visitors a "verify you're human" page, so those are listed as not testable.

With --county it also checks the county map's own link for every district (needs the county's map service).
With --status FILE it saves the results for the map, which shows each municipality's last automatic check, and
compares each PDF with last time's copy (by its fingerprint), so a township that replaces its ordinance PDF is
flagged as changed. The weekly "Check zoning links" workflow on GitHub runs it this way.

Usage: python3 tools/check-zoning-links.py [zoning-links.json] [--county] [--status link-status.json]
Exit code 1 if any link is broken or any page number is out of range.
"""
import json, os, re, subprocess, sys, tempfile, hashlib, datetime, urllib.parse

def collect(data):
    checks = {}
    def add(url, muni, what, page=None):
        if not url:
            return
        if not re.match(r'https?://', url):
            checks.setdefault('LOCAL:' + url, []).append((muni, what, page))
            return
        base, _, frag = url.partition('#')
        m = re.match(r'page=(\d+)', frag)
        checks.setdefault(base, []).append((muni, what, int(m.group(1)) if m else page))
    for muni, e in data.items():
        if muni.startswith('_'):
            continue
        off = int(e.get('pdfPageOffset') or 0)
        pdf = e.get('pdf')
        add(e.get('code'), muni, 'code')
        if pdf:
            add(pdf, muni, 'pdf')
        t = e.get('useTable')
        if t:
            if t.get('url'):
                add(t['url'], muni, 'useTable')
            elif t.get('page') and pdf:
                add(pdf, muni, 'useTable', t['page'] + off)
        for k, v in (e.get('districts') or {}).items():
            if isinstance(v, str):
                v = {'url': v}
            if v.get('url'):
                add(v['url'], muni, 'district ' + k)
            elif v.get('page') and pdf:
                add(pdf, muni, 'district ' + k, v['page'] + off)
    return checks

def covered_municipalities(links):
    """Municipalities whose districts all have their own link here, so the map never falls back to the county's link."""
    entries = links.get('municipalities', links)
    return {name for name, entry in entries.items()
            if isinstance(entry, dict) and (entry.get('districts') or entry.get('wholeCodeLink'))}


def add_county_links(checks, config_path, skip=()):
    """Adds the county map's link for every district, read from the county's map service.
    Skips municipalities the map covers with its own links (their county links are never shown)."""
    config = open(config_path).read()
    service = re.search(r"mapService:\s*'([^']+)'", config).group(1)
    layer_match = re.search(r"zoningLayer:\s*\{\s*match:\s*'([^']+)'", config).group(1)
    muni_field = re.search(r"municipality:\s*'([^']+)'", config).group(1)
    link_field = re.search(r"link:\s*'([^']+)'", config).group(1)
    layers = json.loads(subprocess.run(['curl', '-sL', '--max-time', '120', service + '?f=json'],
                                       capture_output=True, text=True).stdout or '{}').get('layers', [])
    layer = next((l['id'] for l in layers if layer_match.lower() in l['name'].lower()), None)
    if layer is None:
        return 'could not find the zoning layer in ' + service
    query = urllib.parse.urlencode({'where': '1=1', 'outFields': muni_field + ',' + link_field, 'returnGeometry': 'false',
                                    'returnDistinctValues': 'true', 'f': 'json'})
    data = json.loads(subprocess.run(['curl', '-sL', '--max-time', '180', f'{service}/{layer}/query?{query}'],
                                     capture_output=True, text=True).stdout or '{}')
    if not data.get('features'):
        return 'the county map service did not answer'
    for feature in data['features']:
        muni = (feature['attributes'].get(muni_field) or '').strip()
        url = (feature['attributes'].get(link_field) or '').strip()
        if muni and muni not in skip and re.match(r'https?://', url):
            checks.setdefault(url.split('#')[0], []).append((muni, 'county link', None))
    return ''

def pdf_pages(path):
    out = subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', out)
    return int(m.group(1)) if m else None

def fetch(url, folder):
    path = os.path.join(folder, hashlib.md5(url.encode()).hexdigest())
    code = ''
    for _ in range(2):  # township sites are sometimes slow; try twice
        r = subprocess.run(['curl', '-sL', '-A', 'Mozilla/5.0', '--max-time', '180', '-o', path,
                            '-w', '%{http_code}', url], capture_output=True, text=True)
        code = r.stdout.strip()
        if code == '200':
            break
    return code, path

def main():
    args = sys.argv[1:]
    status_path = args[args.index('--status') + 1] if '--status' in args else ''
    if status_path:
        args.remove('--status'); args.remove(status_path)
    county = '--county' in args
    if county:
        args.remove('--county')
    json_path = args[0] if args else 'zoning-links.json'
    root = os.path.dirname(os.path.abspath(json_path))
    links = json.load(open(json_path))
    checks = collect(links)
    county_problem = add_county_links(checks, os.path.join(root, 'county-config.js'), covered_municipalities(links)) if county else ''
    old = {}
    if status_path and os.path.exists(status_path):
        old = json.load(open(status_path)).get('pdfFingerprints', {})
    fingerprints = {}
    broken, changed, untestable, ok = [], [], [], []
    per_muni = {}  # municipality -> list of (result, text)
    def note(uses, result, text):
        for muni in {u[0] for u in uses}:
            per_muni.setdefault(muni, []).append((result, text))
    with tempfile.TemporaryDirectory() as folder:
        for base, uses in sorted(checks.items()):
            munis = ', '.join(sorted({u[0] for u in uses}))
            pages = [u for u in uses if u[2]]
            if base.startswith('LOCAL:'):
                path = os.path.join(root, base[6:])
                if not os.path.exists(path):
                    broken.append(f'{munis}: repository file {base[6:]} is missing')
                    note(uses, 'broken', f'file {base[6:]} is missing')
                    continue
                n = pdf_pages(path)
            else:
                code, path = fetch(base, folder)
                body = open(path, 'rb').read() if os.path.exists(path) else b''
                if b'Just a moment' in body[:5000] or ('ecode360.com' in base and not body.startswith(b'%PDF')) or 'amlegal.com' in base or 'municode.com' in base:
                    untestable.append(f'{munis}: {base}')
                    note(uses, 'untestable', base)
                    continue
                if code != '200':
                    broken.append(f'{munis}: HTTP {code or "no connection"} for {base}')
                    note(uses, 'broken', f'HTTP {code or "no connection"} for {base}')
                    continue
                n = pdf_pages(path) if body.startswith(b'%PDF') else None
                if pages and not n:
                    broken.append(f'{munis}: expected a PDF but got something else at {base}')
                    note(uses, 'broken', f'expected a PDF but got something else at {base}')
                    continue
                if body.startswith(b'%PDF'):
                    fingerprints[base] = hashlib.sha256(body).hexdigest()
                    if old.get(base) and old[base] != fingerprints[base]:
                        changed.append(f'{munis}: the PDF changed since the last check ({n} pages now): {base}')
                        note(uses, 'changed', f'the PDF changed since the last check: {base}')
            bad = [(u[1], u[2]) for u in pages if n and u[2] > n]
            if bad:
                broken.append(f'{munis}: page numbers past the end of the {n}-page PDF: {bad} ({base})')
                note(uses, 'broken', f'page numbers past the end of the {n}-page PDF ({base})')
            else:
                ok.append(f'{munis}: OK' + (f' ({len(pages)} page links, {n} pages)' if pages else '') + f' {base}')
                note(uses, 'ok', base)
    if county_problem:
        broken.append('County map links: ' + county_problem)
    print(f'Broken: {len(broken)}')
    for line in broken: print('  ' + line)
    print(f'Changed: {len(changed)}')
    for line in changed: print('  ' + line)
    print(f'Working: {len(ok)}')
    for line in ok: print('  ' + line)
    print(f'Not testable (site blocks automated visitors): {len(untestable)}')
    for line in untestable: print('  ' + line)
    if status_path:
        rank = ['broken', 'changed', 'ok', 'untestable']
        result = {}
        for muni, items in sorted(per_muni.items()):
            worst = min((r for r, _ in items), key=rank.index)
            result[muni] = {'result': worst, 'problems': sorted({t for r, t in items if r in ('broken', 'changed')})}
        json.dump({'_help': 'Written by tools/check-zoning-links.py, run each week by the Check zoning links workflow. '
                            "'result' per municipality: ok (every link that could be tested opens), changed (an ordinance PDF "
                            'is different from last week: check the page numbers), broken, or untestable (the site blocks '
                            'automated checks, so only a person can check it).',
                   'checked': datetime.date.today().isoformat(), 'municipalities': result,
                   'pdfFingerprints': {**old, **fingerprints}},
                  open(status_path, 'w'), indent=1, sort_keys=False)
        open(status_path, 'a').write('\n')
    sys.exit(1 if broken else 0)

if __name__ == '__main__':
    main()
