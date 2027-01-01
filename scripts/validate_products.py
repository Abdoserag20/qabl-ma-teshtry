#!/usr/bin/env python3
"""Validate every product JSON before it can ship.

Checks (all must pass):
  - required fields present and non-empty
  - category is one of the site's categories
  - specs has at least 4 entries, no empty values
  - sources: at least one entry with url + checked (YYYY-MM-DD)
  - image_source: page + asset + checked
  - image file exists, is a webp, and is bigger than 1 KB
  - slug is unique and file-name matches slug
Optional: --live also fetches each source URL and requires HTTP 200.
"""
import json, os, re, sys, glob, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(ROOT, 'content', 'products')
sys.path.insert(0, ROOT)
from sitegen import config as SITECFG  # noqa: E402
CATS = {c[0] for c in SITECFG.CATEGORIES}
REQUIRED = ['slug', 'name', 'brand', 'model', 'category', 'summary', 'specs', 'sources', 'image', 'image_source']
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def check(path, live=False):
    errs = []
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception as e:
        return ['%s: JSON parse error: %s' % (os.path.basename(path), e)]
    name = os.path.basename(path)
    for k in REQUIRED:
        if not d.get(k):
            errs.append('%s: missing %s' % (name, k))
    if d.get('slug') and name != d['slug'] + '.json':
        errs.append('%s: filename does not match slug %r' % (name, d['slug']))
    if d.get('category') and d['category'] not in CATS:
        errs.append('%s: unknown category %r' % (name, d['category']))
    specs = d.get('specs') or {}
    if isinstance(specs, dict):
        if len(specs) < 4:
            errs.append('%s: only %d specs (need 4+)' % (name, len(specs)))
        for k, v in specs.items():
            if v is None or str(v).strip() == '':
                errs.append('%s: empty spec value for %r' % (name, k))
    srcs = d.get('sources') or []
    if not any(s.get('url') and DATE.match(str(s.get('checked', ''))) for s in srcs):
        errs.append('%s: no source with url + checked date' % name)
    for s in srcs:
        if s.get('url') and not str(s['url']).startswith('http'):
            errs.append('%s: source url not absolute: %r' % (name, s['url']))
    ims = d.get('image_source') or {}
    for k in ('page', 'asset', 'checked'):
        if not ims.get(k):
            errs.append('%s: image_source missing %s' % (name, k))
    img = d.get('image')
    if img:
        p = os.path.join(ROOT, img)
        if not os.path.exists(p):
            errs.append('%s: image file missing: %s' % (name, img))
        elif not img.endswith('.webp'):
            errs.append('%s: image is not webp: %s' % (name, img))
        elif os.path.getsize(p) < 1024:
            errs.append('%s: image suspiciously small (%d bytes)' % (name, os.path.getsize(p)))
    if live:
        for s in srcs:
            u = s.get('url')
            if not u:
                continue
            try:
                req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36', 'Accept-Language': 'ar,en;q=0.9'})
                with urllib.request.urlopen(req, timeout=25) as r:
                    if r.status not in (200, 202):
                        errs.append('%s: source returned %s: %s' % (name, r.status, u))
            except Exception as e:
                errs.append('%s: source unreachable (%s): %s' % (name, e, u))
    return errs


def main():
    live = '--live' in sys.argv
    files = sorted(glob.glob(os.path.join(PROD, '*.json')))
    seen, problems = {}, []
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        slug = d.get('slug')
        if slug in seen:
            problems.append('duplicate slug %r: %s and %s' % (slug, seen[slug], os.path.basename(f)))
        seen[slug] = os.path.basename(f)
        problems += check(f, live=live)
    print('products: %d | categories: %d | live-check: %s' % (len(files), len(CATS), live))
    if problems:
        print('PROBLEMS (%d):' % len(problems))
        for p in problems:
            print(' -', p)
        sys.exit(1)
    print('OK: every product passes')


if __name__ == '__main__':
    main()
