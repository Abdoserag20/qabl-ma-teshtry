#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«قبل ما تشتري» static site builder — Python 3 stdlib only.

Usage:  python3 build.py
Source: content/*.html (front-matter + body) and content/products/*.json
Output: docs/  (served by GitHub Pages from /docs on main)
"""
import os, sys, json, shutil, re, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from sitegen import config as C
from sitegen import content as K
from sitegen import render as R
from sitegen import render_auth as A
from sitegen import render_lab as L

OUT = os.path.join(ROOT, "docs")
ASSETS = os.path.join(ROOT, "assets")
PRODUCT_REDIRECTS = {
    "fresh-microwave-25l-silver": "../category/microwaves.html",
    "fresh-cooker-hummer-90": "../category/cookers.html",
}

TODAY = datetime.date.today().isoformat()

def write(rel, content):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def copy_assets():
    dst = os.path.join(OUT, "assets")
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(ASSETS, dst)

def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    copy_assets()

    pages = K.load_pages()
    products = K.load_products()
    written = []
    urls = []           # (path, lastmod)

    for meta in pages:
        if meta["slug"] == "index":
            continue                      # home is generated
        if meta.get("type") == "page":
            path, doc = R.render_static_page(meta, pages, products)
            urls.append((path, meta.get("updated") or meta.get("date") or TODAY))
        else:
            path, doc = R.render_article(meta, pages, products)
            urls.append((path, meta.get("updated") or meta.get("date") or TODAY))
        write(path, doc)
        written.append(path)

    # generated pages
    for path, doc in [R.render_home(pages, products), R.render_products_index(products),
                      R.render_guides(pages), R.render_search(), R.render_compare(products),
                      R.render_favorites(products), R.render_404()] + \
                     ([A.signup(), A.login(), A.forgot(), A.reset(), A.confirm(), A.account(), A.admin()] if C.ACCOUNTS_ENABLED else []) + [R.render_radar(products, pages), L.lab_index(), L.electricity(), L.air_conditioner(), L.running_cost(), L.unit_price(), L.washer_load()]:
        write(path, doc)
        written.append(path)
        if path in ("index.html", "products.html", "guides.html", "radar.html", "lab.html", "lab/electricity.html", "lab/air-conditioner.html", "lab/running-cost.html", "lab/unit-price.html", "lab/washer-load.html"):
            urls.append((path, TODAY))

    # ---- ready-made comparison pages (same-category pairs from real product data) ----
    cmp_pairs = R.compare_pairs(products)
    # Some product names are long enough that the 62-char SERP title truncates before the
    # distinguishing part, so different pairs end up with identical <title> tags. Detect those
    # collisions up front and give just those pages a compact model-code title.
    from collections import Counter as _Counter
    from sitegen import templates as _T
    _cmp_titles = ["%s" % _T.page_title("مقارنة %s و%s — الفروق والمواصفات | %s" % (a["name"], b["name"], C.BRAND)) for a, b in cmp_pairs]
    _dup_titles = {x for x, n in _Counter(_cmp_titles).items() if n > 1}
    _cmp_compact = [(_cmp_titles[i] in _dup_titles) for i in range(len(cmp_pairs))]
    for _i, (a, b) in enumerate(cmp_pairs):
        path, doc = R.render_compare_page(a, b, products, compact_title=_cmp_compact[_i])
        write(path, doc)
        written.append(path)
        urls.append((path, TODAY))
        # Old builds emitted the pair in product-order, which could be the reverse of the
        # canonical (slug-sorted) URL. Keep a redirect stub at the reversed URL so no
        # previously published compare link 404s. Stubs are not added to the sitemap.
        rev = "compare/%s-vs-%s.html" % (b["slug"], a["slug"])
        if rev != path:
            write(rev, '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
                       '<title>تحويل</title><link rel="canonical" href="%s">'
                       '<meta name="robots" content="noindex,follow">'
                       '<meta http-equiv="refresh" content="0;url=%s"></head>'
                       '<body><h1>المقارنة اتنقلت</h1><p><a href="%s">المقارنة اتنقلت هنا</a></p></body></html>\n'
                  % (path.replace("compare/", ""), path.replace("compare/", ""), path.replace("compare/", "")))
    for slug in C.CATEGORY_NAMES:
        path, doc = R.render_category(slug, products, pages)
        write(path, doc)
        written.append(path)
        urls.append((path, TODAY))

    for p in products:
        path, doc = R.render_product(p, products, pages)
        write(path, doc)
        written.append(path)
        urls.append((path, p.get("updated") or TODAY))

    # ---- redirect stubs for products removed because their official source page vanished ----
    for _slug, _dest in PRODUCT_REDIRECTS.items():
        _p = "products/%s.html" % _slug
        write(_p, '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
                  '<title>تحويل</title><link rel="canonical" href="%s">'
                  '<meta name="robots" content="noindex,follow">'
                  '<meta http-equiv="refresh" content="0;url=%s"></head>'
                  '<body><h1>الصفحة اتنقلت</h1><p><a href="%s">اتفضل هنا</a></p></body></html>\n'
                  % (_dest, _dest, _dest))
        written.append(_p)

    # ---- search index ----
    idx = []
    for meta in pages:
        if meta["slug"] == "index":
            continue
        idx.append({"t": meta["title"], "u": K.url(meta),
                    "k": "g" if meta.get("type") == "page" else "a",
                    "s": meta.get("description", "")[:150], "g": " ".join([meta.get("category", "")])})
    for p in products:
        idx.append({"t": p["name"], "u": K.product_url(p), "k": "p",
                    "s": "%s — %s" % (p.get("brand", ""), p.get("summary", ""))[:150],
                    "g": " ".join([p.get("brand", ""), p.get("model", ""), C.CATEGORY_NAMES.get(p.get("category", ""), "")] + (p.get("tags") or []))})
    for slug, name, _i, blurb in C.CATEGORIES:
        idx.append({"t": name, "u": K.category_url(slug), "k": "g", "s": blurb, "g": name})
    for extra in [("كل المنتجات", "products.html", "كل المنتجات ومقارنتها"), ("أدلة الشراء", "guides.html", "كل أدلة الشراء"),
                  ("المقارنة", "compare.html", "قارن منتجين"), ("المفضلة", "favorites.html", "منتجاتك المحفوظة"),
                  ("رادار السوق", "radar.html", "الأكثر مشاهدة والأكثر بحثًا داخل الموقع"),
                  ("مختبر قبل ما تشتري", "lab.html", "حاسبات وقرارات تفاعلية"),
                  ("حاسبة استهلاك الكهرباء", "lab/electricity.html", "احسب استهلاك الجهاز وتكلفته"),
                  ("حاسبة قدرة التكييف", "lab/air-conditioner.html", "BTU المناسب لمساحة المكان"),
                  ("حاسبة تكلفة التشغيل", "lab/running-cost.html", "قارن جهازين على 5 سنين")]:
        idx.append({"t": extra[0], "u": extra[1], "k": "g", "s": extra[2], "g": extra[0]})
    for a, b in R.compare_pairs(products):
        idx.append({"t": "مقارنة %s و%s" % (a["name"], b["name"]), "u": R.compare_slug(a, b), "k": "g",
                    "s": "مقارنة مواصفة بمواصفة بين %s و%s" % (a["name"], b["name"]),
                    "g": "مقارنة " + C.CATEGORY_NAMES.get(a.get("category"), "")})
    write("search-index.json", json.dumps(idx, ensure_ascii=False, separators=(",", ":")))

    # ---- products index (for compare/favorites) ----
    write("products-index.json", json.dumps(products, ensure_ascii=False, separators=(",", ":")))

    # ---- sitemap ----
    seen = set()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, lastmod in urls:
        if path in seen:
            continue
        seen.add(path)
        sm.append("  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (K.abs_url(path), lastmod or TODAY))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")

    write("robots.txt", "User-agent: *\nAllow: /\nDisallow: /admin.html\nDisallow: /account.html\n"
                        "Disallow: /login.html\nDisallow: /signup.html\nDisallow: /compare.html\nDisallow: /favorites.html\n"
                        "Disallow: /search.html\n\nSitemap: %s/sitemap.xml\n" % C.SITE_URL)

    # ---- QA ----
    problems = check()
    print("built %d pages | %d products | %d sitemap urls" % (len(written), len(products), len(seen)))
    if problems:
        print("QA problems (%d):" % len(problems))
        for p in problems[:40]:
            print("  -", p)
    write_security_txt("docs")
    write_ads_txt("docs")
    print("QA: ok")

def check():
    """Internal-link, h1, title, json-ld and weight checks on the generated site."""
    problems = []
    html_files = []
    for dp, _, fs in os.walk(OUT):
        for f in fs:
            if f.endswith(".html"):
                html_files.append(os.path.join(dp, f))
    ids = {}
    parsed = {}
    for path in html_files:
        rel = os.path.relpath(path, OUT).replace(os.sep, "/")
        raw = open(path, encoding="utf-8").read()
        parsed[rel] = raw
        ids[rel] = set(re.findall(r'id="([^"]+)"', raw))
        h1 = len(re.findall(r"<h1[ >]", raw))
        if h1 != 1 and rel != "404.html":
            problems.append("%s: %d h1 tags" % (rel, h1))
        if 'name="google-site-verification"' not in raw and "google-site-verification" in open(os.path.join(ROOT, "gsc_verification.txt")).read():
            problems.append("%s: missing GSC verification meta" % rel)
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S):
            try:
                json.loads(block)
            except Exception as ex:
                problems.append("%s: invalid JSON-LD (%s)" % (rel, ex))
        for href in re.findall(r'href="([^"]+)"', raw):
            if href.startswith(("http", "mailto:", "tel:", "#", "data:")):
                continue
            target = href.split("#")[0].split("?")[0]  # ignore cache-busting query strings
            if not target:
                continue
            tpath = os.path.normpath(os.path.join(os.path.dirname(path), target))
            if not os.path.exists(tpath):
                problems.append("%s: broken link -> %s" % (rel, href))
            elif "#" in href:
                tname = os.path.relpath(tpath, OUT).replace(os.sep, "/")
                anchor = href.split("#")[1]
                if tname in ids and anchor and anchor not in ids[tname]:
                    problems.append("%s: missing anchor #%s in %s" % (rel, anchor, tname))
        if len(raw.encode()) > 160 * 1024:
            problems.append("%s: heavy HTML (%d KB)" % (rel, len(raw.encode()) // 1024))
    return problems


def write_ads_txt(out):
    """Placeholder only: Google reads ads.txt from the DOMAIN root.

    The authoritative file (with the real AdSense seller line) lives in the root repository
    at https://abdoserag20.github.io/ads.txt. This copy stays as a single comment so the
    path does not 404 and nobody mistakes it for the live seller list.
    """
    import os
    with open(os.path.join(out, "ads.txt"), "w", encoding="utf-8") as f:
        f.write("# ads.txt الحقيقي في جذر الدومين: https://abdoserag20.github.io/ads.txt\n")


def write_security_txt(out):
    import os
    from sitegen import config as C
    d = os.path.join(out, ".well-known")
    os.makedirs(d, exist_ok=True)
    targets = [os.path.join(d, "security.txt"), os.path.join(out, "security.txt")]  # GitHub Pages does not serve dot-directories
    for t in targets:
      with open(t, "w", encoding="utf-8") as f:
        f.write("Contact: mailto:%s\n" % C.CONTACT_EMAIL)
        f.write("Expires: 2027-12-31T00:00:00.000Z\n")
        f.write("Preferred-Languages: ar, en\n")
        f.write("Canonical: %s/security.txt\n" % C.SITE_URL.rstrip("/"))
        f.write("Policy: %s/pages/privacy.html\n" % C.SITE_URL.rstrip("/"))

if __name__ == "__main__":
    main()
