#!/usr/bin/env python3
"""Checks every web address in zoning-links.json.

For each link it reports whether it still opens, and for PDFs whether every page
number the map links to is inside the PDF. eCode360 and American Legal show
automated visitors a "verify you're human" page, so those are listed as not testable.

Usage: python3 tools/check-zoning-links.py [zoning-links.json]
Exit code 1 if any link is broken or any page number is out of range.
"""
import json, os, re, subprocess, sys, tempfile, hashlib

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
    json_path = sys.argv[1] if len(sys.argv) > 1 else 'zoning-links.json'
    root = os.path.dirname(os.path.abspath(json_path))
    checks = collect(json.load(open(json_path)))
    broken, untestable, ok = [], [], []
    with tempfile.TemporaryDirectory() as folder:
        for base, uses in sorted(checks.items()):
            munis = ', '.join(sorted({u[0] for u in uses}))
            pages = [u for u in uses if u[2]]
            if base.startswith('LOCAL:'):
                path = os.path.join(root, base[6:])
                if not os.path.exists(path):
                    broken.append(f'{munis}: repository file {base[6:]} is missing')
                    continue
                n = pdf_pages(path)
            else:
                code, path = fetch(base, folder)
                body = open(path, 'rb').read() if os.path.exists(path) else b''
                if b'Just a moment' in body[:5000] or ('ecode360.com' in base and not body.startswith(b'%PDF')) or 'amlegal.com' in base or 'municode.com' in base:
                    untestable.append(f'{munis}: {base}')
                    continue
                if code != '200':
                    broken.append(f'{munis}: HTTP {code or "no connection"} for {base}')
                    continue
                n = pdf_pages(path) if body.startswith(b'%PDF') else None
                if pages and not n:
                    broken.append(f'{munis}: expected a PDF but got something else at {base}')
                    continue
            bad = [(u[1], u[2]) for u in pages if n and u[2] > n]
            if bad:
                broken.append(f'{munis}: page numbers past the end of the {n}-page PDF: {bad} ({base})')
            else:
                ok.append(f'{munis}: OK' + (f' ({len(pages)} page links, {n} pages)' if pages else '') + f' {base}')
    print(f'Broken: {len(broken)}')
    for line in broken: print('  ' + line)
    print(f'Working: {len(ok)}')
    for line in ok: print('  ' + line)
    print(f'Not testable (site blocks automated visitors): {len(untestable)}')
    for line in untestable: print('  ' + line)
    sys.exit(1 if broken else 0)

if __name__ == '__main__':
    main()
