#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site builder for «قبل ما تشتري» — zero dependencies."""
import os, re, html, datetime, shutil, json

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "docs")
SITE_URL = "https://abdoserag20.github.io/qabl-ma-teshtry"
BRAND = "قبل ما تشتري"
TAGLINE = "دليل شراء الأجهزة المنزلية — بالمواصفات، مش بالإعلانات"

CSS = """
:root{--ink:#14181d;--muted:#5c6672;--line:#e2ddd3;--bg:#fbfaf7;--card:#fff;--accent:#0f6b52;--accent-soft:#eaf3ef;--warn:#8a4b12;--warn-soft:#fdf3e7}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Segoe UI","Noto Naskh Arabic",Tahoma,Arial,sans-serif;line-height:1.9;font-size:17px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:760px;margin:0 auto;padding:0 18px}
header.site{border-bottom:1px solid var(--line);background:var(--card)}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;gap:14px;padding-top:14px;padding-bottom:14px;flex-wrap:wrap}
.brand{font-weight:700;font-size:20px;color:var(--ink)}
.brand span{color:var(--accent)}
nav a{color:var(--muted);font-size:15px;margin-inline-start:14px}
main{padding:26px 0 40px}
h1{font-size:30px;line-height:1.5;margin:0 0 10px}
h2{font-size:22px;margin:32px 0 10px;line-height:1.5}
h3{font-size:18px;margin:22px 0 8px}
p,li{margin:0 0 12px}
ul,ol{padding-inline-start:22px}
.meta{color:var(--muted);font-size:14px;margin-bottom:22px}
.lede{font-size:19px;color:#26303a;margin-bottom:22px}
.box{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:22px 0}
.box h3{margin-top:0}
.box.accent{background:var(--accent-soft);border-color:#cfe4dc}
.box.warn{background:var(--warn-soft);border-color:#f0dcc0}
table{width:100%;border-collapse:collapse;margin:18px 0;font-size:15px}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:right;vertical-align:top}
th{background:#f3f0e9;font-weight:700}
.cards{display:grid;grid-template-columns:1fr;gap:14px;margin:22px 0}
@media(min-width:640px){.cards{grid-template-columns:1fr 1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.card h3{margin:0 0 6px;font-size:18px}
.card p{margin:0;color:var(--muted);font-size:15px}
footer.site{border-top:1px solid var(--line);padding:24px 0 40px;color:var(--muted);font-size:14px;background:var(--card)}
footer.site a{color:var(--muted)}
.crumbs{font-size:14px;color:var(--muted);margin-bottom:14px}
.crumbs a{color:var(--muted)}
.note{font-size:14px;color:var(--muted)}
.calc{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;margin:22px 0}
.calc label{display:block;margin:10px 0 4px;font-size:15px;color:#26303a}
.calc input,.calc select{width:100%;padding:9px 10px;border:1px solid var(--line);border-radius:8px;font-size:16px;font-family:inherit;background:#fff}
.calc button{margin-top:14px;padding:11px 18px;border:0;border-radius:9px;background:var(--accent);color:#fff;font-size:16px;font-family:inherit;cursor:pointer}
.calc .out{margin-top:14px;padding:12px 14px;background:var(--accent-soft);border-radius:9px;font-weight:700}
input[type=button]{-webkit-appearance:none}
"""

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="{brand}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="{root}style.css">
{verif}
{jsonld}
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="{root}index.html">قبل ما <span>تشتري</span></a>
<nav><a href="{root}index.html">الرئيسية</a><a href="{root}pages/about.html">من نحن</a><a href="{root}pages/methodology.html">المنهجية</a><a href="{root}pages/disclosure.html">الإفصاح</a></nav>
</div></header>
<main><div class="wrap">
"""

FOOT = """</div></main>
<footer class="site"><div class="wrap">
<p><strong>{brand}</strong> — {tagline}</p>
<p class="note">المحتوى مبني على المواصفات المنشورة من الشركات المصنّعة وتجارب المستخدمين، وليس على تجربة يدوية للمنتجات. لا نعرض أسعارًا؛ السعر النهائي والتوفر يظهران على صفحة المتجر نفسها.</p>
<p class="note"><a href="{root}pages/about.html">من نحن</a> · <a href="{root}pages/methodology.html">المنهجية</a> · <a href="{root}pages/disclosure.html">إفصاح العمولة</a> · <a href="{root}pages/privacy.html">الخصوصية</a> · <a href="{root}pages/terms.html">الشروط</a></p>
<p class="note">© 2026 {brand}</p>
</div></footer>
</body></html>
"""

def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit("bad front-matter: " + path)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2).strip()

def jsonld_article(meta, url):
    d = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": meta.get("title", ""),
        "description": meta.get("description", ""),
        "inLanguage": "ar",
        "datePublished": meta.get("date", "2026-12-25"),
        "dateModified": meta.get("updated", meta.get("date", "2026-12-25")),
        "author": {"@type": "Organization", "name": BRAND},
        "publisher": {"@type": "Organization", "name": BRAND},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
    }
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"

def render(meta, body, depth, titles=None):
    slug = meta["slug"]
    if slug == "index":
        depth = 0
    root = "../" * depth
    if slug == "index":
        url = SITE_URL + "/"
        rel = "index.html"
    elif meta.get("type") == "page":
        url = f"{SITE_URL}/pages/{slug}.html"
        rel = f"pages/{slug}.html"
    else:
        url = f"{SITE_URL}/{slug}.html"
        rel = f"{slug}.html"
    title = meta["title"]
    if slug != "index":
        title = f"{title} | {BRAND}"
    desc = meta.get("description", TAGLINE)
    if slug == "index":
        ld = ""
    elif meta.get("type") == "page":
        ld = '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"WebPage","name":meta["title"],"description":meta.get("description",""),"inLanguage":"ar","url":url}, ensure_ascii=False) + "</script>"
    else:
        ld = jsonld_article(meta, url)
    verif = ""
    vf = os.path.join(ROOT, "gsc_verification.txt")
    if os.path.exists(vf):
        tok = open(vf, encoding="utf-8").read().strip()
        if tok:
            verif = f'<meta name="google-site-verification" content="{tok}">'
    head = HEAD.format(title=html.escape(title), desc=html.escape(desc), url=url,
                       root=root, brand=BRAND, ogtype="article" if meta.get("type") != "page" else "website",
                       jsonld=ld, verif=verif)
    foot = FOOT.format(root=root, brand=BRAND, tagline=TAGLINE)
    crumbs = ""
    if slug != "index":
        back = f'{root}index.html'
        crumbs = f'<div class="crumbs"><a href="{back}">الرئيسية</a> / {html.escape(meta.get("crumb", meta["title"]))}</div>\n'
    meta_line = ""
    if meta.get("type") != "page" and slug != "index":
        ar_months = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
        def ar_date(d):
            try:
                y, m, dd = [int(x) for x in d.split("-")]
                return f"{dd} {ar_months[m-1]} {y}"
            except Exception:
                return d
        meta_line = f'<p class="meta">آخر تحديث: {ar_date(meta.get("updated", meta.get("date","")))} · قراءة {meta.get("read","6")} دقائق</p>\n'
    extra = ""
    # FAQ block (visible + FAQPage schema)
    faq_raw = meta.get("faq")
    if faq_raw:
        try:
            faq = json.loads(faq_raw)
        except Exception:
            faq = []
        if faq:
            items = "".join(
                f'<h3>{html.escape(q["q"])}</h3><p>{html.escape(q["a"])}</p>' for q in faq)
            extra += f'<div class="box faq"><h2>أسئلة شائعة</h2>{items}</div>\n'
            ld2 = {"@context": "https://schema.org", "@type": "FAQPage",
                   "mainEntity": [{"@type": "Question", "name": q["q"],
                                   "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faq]}
            extra += '<script type="application/ld+json">' + json.dumps(ld2, ensure_ascii=False) + "</script>\n"
    # related links
    rel_raw = meta.get("related")
    if rel_raw and titles:
        links = []
        for sl in [x.strip() for x in rel_raw.split(",") if x.strip()]:
            if sl in titles:
                links.append(f'<li><a href="{root}{sl}.html">{html.escape(titles[sl])}</a></li>')
        if links:
            extra += '<div class="box"><h3>أدلة ذات صلة</h3><ul>' + "".join(links) + "</ul></div>\n"
    out = head + crumbs + meta_line + body + "\n" + extra + foot
    dest = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w", encoding="utf-8").write(out)
    return {"slug": slug, "rel": rel, "title": meta["title"], "desc": desc,
            "date": meta.get("date",""), "type": meta.get("type","article"),
            "order": int(meta.get("order","0"))}

def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    open(os.path.join(OUT, "style.css"), "w", encoding="utf-8").write(CSS)
    parsed = []
    titles = {}
    for name in sorted(os.listdir(CONTENT)):
        if not name.endswith(".html"):
            continue
        meta, body = parse(os.path.join(CONTENT, name))
        parsed.append((meta, body))
        if meta.get("type") != "page" and meta.get("slug") != "index":
            titles[meta["slug"]] = meta["title"]
    items = []
    for meta, body in parsed:
        depth = 1 if meta.get("type") == "page" else 0
        items.append(render(meta, body, depth, titles))
    arts = [i for i in items if i["type"] == "article"]
    arts.sort(key=lambda x: x["date"], reverse=True)
    # sitemap
    urls = []
    for i in items:
        loc = SITE_URL + "/" + ("" if i["rel"] == "index.html" else i["rel"])
        urls.append(f"<url><loc>{loc}</loc><lastmod>2026-12-25</lastmod></url>")
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"built {len(items)} pages, {len(arts)} articles")

if __name__ == "__main__":
    main()
