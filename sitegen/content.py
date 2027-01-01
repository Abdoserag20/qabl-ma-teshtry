# -*- coding: utf-8 -*-
"""Load content: front-matter HTML pages and product JSON files."""
import os, re, json, glob
from . import config as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
PRODUCTS_DIR = os.path.join(CONTENT, "products")

def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit("bad front-matter: " + path)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2).strip()

def load_pages():
    pages = []
    for path in sorted(glob.glob(os.path.join(CONTENT, "*.html"))):
        meta, body = parse(path)
        meta["body"] = body
        meta.setdefault("type", "article")
        meta["slug"] = meta.get("slug") or os.path.splitext(os.path.basename(path))[0]
        if "faq" in meta and isinstance(meta["faq"], str):
            try:
                meta["faq"] = json.loads(meta["faq"])
            except Exception:
                meta["faq"] = []
        meta.setdefault("faq", [])
        if "sources" in meta and isinstance(meta["sources"], str):
            try:
                meta["sources"] = json.loads(meta["sources"])
            except Exception:
                meta["sources"] = []
        meta.setdefault("sources", [])
        meta["related"] = [s.strip() for s in meta.get("related", "").split(",") if s.strip()]
        meta["category"] = meta.get("category") or C.ARTICLE_CATS.get(meta["slug"], "")
        pages.append(meta)
    return pages

def load_products():
    items = []
    for path in sorted(glob.glob(os.path.join(PRODUCTS_DIR, "*.json"))):
        with open(path, encoding="utf-8") as f:
            p = json.load(f)
        p.setdefault("id", p["slug"])
        p.setdefault("tags", [])
        p.setdefault("specs_short", [])
        items.append(p)
    items.sort(key=lambda p: (p.get("order", 999), p.get("name", "")))
    return items

def url(meta):
    """Public path of a content page, relative to site root."""
    if meta["slug"] == "index":
        return "index.html"
    if meta.get("type") == "page":
        return "pages/%s.html" % meta["slug"]
    return "%s.html" % meta["slug"]

def product_url(p):
    return "products/%s.html" % p["slug"]

def category_url(slug):
    return "category/%s.html" % slug

def abs_url(path):
    return C.SITE_URL.rstrip("/") + "/" + path.lstrip("/")
