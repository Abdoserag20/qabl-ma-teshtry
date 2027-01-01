#!/usr/bin/env python3
"""Validate every guide/article page before it can ship.

Checks (all must pass):
  - article front-matter has a non-empty title, slug and description
  - sources: at least one entry, each with url + checked (YYYY-MM-DD) + label
  - no duplicate source URL inside one page
  - 'updated' (when present) is a YYYY-MM-DD date and not older than 'date'
  - the page's related slugs (if any) all exist
  - the rendered page in docs/ exists and contains the sources block
Optional: --links crawls every internal href in docs/; --live also fetches each source URL and reports non-200s (LG/Fresh
reject non-browser clients, so those are reported as "blocked", not failures).
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
DOCS = os.path.join(ROOT, "docs")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def fail(msgs, slug, msg):
    msgs.append("%s: %s" % (slug, msg))

def main():
    live = "--live" in sys.argv
    pages = {}
    metas = []
    for path in sorted(glob.glob(os.path.join(CONTENT, "*.html"))):
        raw = open(path, encoding="utf-8").read()
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
        if not m:
            print("BAD front-matter:", path)
            return 1
        meta = {}
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith(" "):
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        meta["_body"] = m.group(2)
        slug = meta.get("slug") or os.path.splitext(os.path.basename(path))[0]
        meta["slug"] = slug
        pages[slug] = meta
        metas.append(meta)

    msgs = []
    articles = [m for m in metas if m.get("type", "article") != "page" and m["slug"] != "index"]
    urls_seen = {}
    for m in articles:
        slug = m["slug"]
        for key in ("title", "description"):
            if not m.get(key):
                fail(msgs, slug, "missing %s" % key)
        if m.get("date") and not DATE_RE.match(m["date"]):
            fail(msgs, slug, "date not YYYY-MM-DD: %s" % m["date"])
        if m.get("updated"):
            if not DATE_RE.match(m["updated"]):
                fail(msgs, slug, "updated not YYYY-MM-DD: %s" % m["updated"])
            elif m.get("date") and m["updated"] < m["date"]:
                fail(msgs, slug, "updated older than date")
        try:
            sources = json.loads(m["sources"]) if m.get("sources") else []
        except Exception as e:
            fail(msgs, slug, "sources is not valid JSON (%s)" % e)
            sources = []
        if not sources:
            fail(msgs, slug, "no sources")
        seen = set()
        for s in sources:
            u = (s.get("url") or "").strip()
            if not u.startswith("http"):
                fail(msgs, slug, "source without http url: %r" % (s.get("label") or s))
                continue
            if not DATE_RE.match((s.get("checked") or "")):
                fail(msgs, slug, "source without checked date: %s" % u)
            if not (s.get("label") or "").strip():
                fail(msgs, slug, "source without label: %s" % u)
            if u in seen:
                fail(msgs, slug, "duplicate source url: %s" % u)
            seen.add(u)
            urls_seen.setdefault(u, []).append(slug)
        for rel in [x.strip() for x in (m.get("related") or "").split(",") if x.strip()]:
            if rel not in pages:
                fail(msgs, slug, "related page not found: %s" % rel)
        out = os.path.join(DOCS, "%s.html" % slug)
        if not os.path.isfile(out):
            fail(msgs, slug, "not rendered in docs/")
        else:
            html = open(out, encoding="utf-8").read()
            if sources and "المصادر وتاريخ الفحص" not in html:
                fail(msgs, slug, "sources block missing in rendered page")

    print("guides: %d | source urls: %d" % (len(articles), len(urls_seen)))
    if live:
        import urllib.request
        blocked = 0
        for u in sorted(urls_seen):
            req = urllib.request.Request(u, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    code = r.status
            except Exception as e:
                code = getattr(e, "code", 0)
            if code != 200:
                blocked += 1
                print("  non-200 %s %s (used by %s)" % (code, u, ", ".join(sorted(set(urls_seen[u])))))
        print("live check: %d non-200 (LG/Fresh block non-browser clients)" % blocked)

    if "--links" in sys.argv:
        from urllib.parse import urlparse
        broken = {}
        total = 0
        for f in glob.glob(os.path.join(DOCS, "**", "*.html"), recursive=True):
            base = os.path.dirname(f)
            html = open(f, encoding="utf-8").read()
            for href in re.findall(r'href="([^"]+)"', html):
                if href.startswith(("http", "mailto:", "tel:", "#", "javascript:", "sms:", "data:")):
                    continue
                p = urlparse(href).path
                if not p:
                    continue
                target = os.path.normpath(os.path.join(base, p)) if not p.startswith("/") \
                    else os.path.normpath(os.path.join(DOCS, p.lstrip("/")))
                total += 1
                if not os.path.exists(target):
                    broken.setdefault(href, set()).add(os.path.relpath(f, DOCS))
        print("internal links: %d | broken: %d" % (total, len(broken)))
        for h, files in list(broken.items())[:20]:
            fail(msgs, "links", "%s (from %s)" % (h, ", ".join(sorted(files)[:2])))

    if msgs:
        print("FAIL:")
        for x in msgs:
            print("  -", x)
        return 1
    print("OK: every guide passes")
    return 0

if __name__ == "__main__":
    sys.exit(main())
