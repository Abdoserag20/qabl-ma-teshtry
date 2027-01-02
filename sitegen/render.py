# -*- coding: utf-8 -*-
"""Page renderers."""
import re, json, html
from . import config as C
from . import content as K
from .templates import e, ICONS, head, header, footer, scripts, search_block

ORG = {"@type": "Organization", "name": C.BRAND, "url": C.SITE_URL + "/",
       "logo": {"@type": "ImageObject", "url": C.SITE_URL + "/assets/img/logo.svg"}}
# No SearchAction: our internal search page is deliberately disallowed in robots.txt,
# so advertising it as a sitelinks searchbox would point Google at a blocked URL.
WEBSITE = {"@type": "WebSite", "name": C.BRAND, "url": C.SITE_URL + "/", "inLanguage": "ar"}

def _affiliate():
    """Single source of truth for Amazon affiliate links (data/affiliate.json).

    Each item carries page, slug, model, asin, tag, url, verified_at and buy_enabled.
    A button renders only when buy_enabled is true AND the item has an asin and a url —
    so a product without a verified ASIN never gets a dead or untagged link.
    """
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "affiliate.json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"tag": "", "items": []}


AFF = _affiliate()


def aff_items(page):
    """Buy-button items for a page path such as 'products/<slug>.html'."""
    return [x for x in (AFF.get("items") or [])
            if x.get("page") == page and x.get("buy_enabled") and x.get("asin") and x.get("url")]


def aff_unavailable(page):
    """Items whose ASIN is verified but the listing is currently out of stock.

    They render a one-line note instead of a button. Products with no verified ASIN
    never reach this list, so they keep showing nothing at all.
    """
    return [x for x in (AFF.get("items") or [])
            if x.get("page") == page and x.get("asin_verified") and x.get("available") is False]


def aff_oos_note():
    return '<p class="aff-oos small muted">مش متوفر على أمازون مصر دلوقتي</p>'


def aff_button(item, slot="buy-primary", depth=1, label=""):
    """Amazon buy button. Markup and attributes are fixed by the affiliate spec.

    `label` prints the model above the button so two buttons next to each other stay
    distinguishable (the button text itself never changes).
    """
    root = "../" * depth
    btn = ('<a class="qmt-buy" href="%s" rel="sponsored nofollow noopener" target="_blank" '
           'data-asin="%s" data-slot="%s">شوف السعر على أمازون</a>'
           % (e(item["url"]), e(item["asin"]), e(slot)))
    if label:
        return '<div class="qmt-buy-item"><span class="qmt-buy-label">%s</span>%s</div>' % (e(label), btn)
    return btn


def aff_disclosure(depth=1):
    """One commission line per page, with a link to the disclosure page."""
    root = "../" * depth
    return ('<p class="aff-note small muted">الروابط دي روابط عمولة: لو اشتريت من خلالها بناخد عمولة من أمازون، '
            'والسعر اللي بتدفعه مش بيتغير. <a href="%spages/disclosure.html">تفاصيل الإفصاح</a></p>' % root)


def aff_for_slug(slug, depth=1):
    """(button_html, disclosure_html) for a product page slug."""
    page = "products/%s.html" % slug
    items = aff_items(page)
    if items:
        return aff_button(items[0], "buy-primary", depth), aff_disclosure(depth)
    if aff_unavailable(page):
        return aff_oos_note(), aff_disclosure(depth)
    return "", ""


def aff_inject(body, page, depth=1):
    """Replace {{aff:MODEL}} placeholders in an article body with buy buttons.

    Returns (body, disclosure_html). Placeholders whose model has no enabled ASIN are
    replaced with an empty string so no placeholder ever reaches the published page.
    """
    items = {x.get("model"): x for x in aff_items(page)}
    oos = {x.get("model") for x in aff_unavailable(page)}
    used = []

    def rep(m):
        model = m.group(1).strip()
        item = items.get(model)
        if item:
            used.append(item)
            return aff_button(item, "best5-card", depth, label=item.get("model", ""))
        if model in oos:
            used.append(model)
            return aff_oos_note()
        return ""

    body = re.sub(r"\{\{aff:([^}]+)\}\}", rep, body)
    return body, (aff_disclosure(depth) if used else "")


def crumbs(items, depth):
    root = "../" * depth
    out = []
    for i, (href, label) in enumerate(items):
        if i:
            out.append('<span aria-hidden="true">/</span>')
        if href:
            out.append('<a href="%s%s">%s</a>' % (root, href, e(label)))
        else:
            out.append('<span aria-current="page">%s</span>' % e(label))
    return '<nav class="breadcrumbs" aria-label="مسار التنقل">%s</nav>' % "".join(out)

def crumb_ld(items):
    """Breadcrumb JSON-LD. The current page is the last crumb and carries no `item`,
    which is what Google expects; a null url is invalid."""
    out = []
    for i, (href, label) in enumerate(items):
        node = {"@type": "ListItem", "position": i + 1, "name": label}
        if href:
            node["item"] = C.SITE_URL + "/" + href
        out.append(node)
    return {"@type": "BreadcrumbList", "itemListElement": out}

def ar_date(d):
    months = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    try:
        y, m, dd = [int(x) for x in d.split("-")]
        return "%d %s %d" % (dd, months[m - 1], y)
    except Exception:
        return d or ""

def read_time(body):
    txt = re.sub(r"<[^>]+>", " ", body)
    words = len([w for w in txt.split() if w.strip()])
    return max(3, round(words / 180))

def article_card(meta, depth, show_cat=True):
    root = "../" * depth
    cat = C.CATEGORY_NAMES.get(meta.get("category", ""), "")
    return f"""<article class="card card--link reveal">
  <a href="{root}{K.url(meta)}">
    <div class="card-meta">{('<span class="badge">%s</span>' % e(cat)) if cat and show_cat else ''}<span>%s</span><span class="dot-sep"></span><span>%d دقائق قراءة</span></div>
    <h3>{e(meta['title'])}</h3>
    <p>{e(meta.get('description','')[:130])}</p>
    <span class="link-arrow mt-2">اقرأ الدليل {ICONS['arrow']}</span>
  </a>
</article>"""

def product_card(p, depth):
    root = "../" * depth
    specs = "".join('<span class="spec">%s</span>' % e(s) for s in (p.get("specs_short") or [])[:3])
    rating = ""
    if p.get("rating"):
        rating = ('<span class="rating"><span class="stars" aria-hidden="true">★</span><b>%s</b><span>/٥</span>'
                  '<span class="muted">(%s)</span></span>') % (e(p["rating"]["value"]), e(p["rating"]["count"]))
    media = ('<img src="%s%s" alt="%s" loading="lazy" width="%d" height="%d" decoding="async">'
             % (root, p["image"], e(p["name"]), int(p.get("image_w") or 400), int(p.get("image_h") or 300))) if p.get("image") \
        else '<div class="ph">صورة المنتج — مش متوفرة</div>'
    badge = ('<span class="badge %s">%s</span>' % (p.get("badge_class", ""), e(p["badge"]))) if p.get("badge") else ""
    return f"""<article class="product reveal">
  <div class="product-media">{media}{badge}</div>
  <div class="product-body">
    <span class="product-brand">{e(p.get('brand',''))}</span>
    <h3 class="product-title"><a href="{root}{K.product_url(p)}">{e(p['name'])}</a></h3>
    <div class="product-specs">{specs}</div>
    <div class="product-foot">{rating}
      <button class="icon-btn" type="button" data-fav="{e(p['id'])}" aria-pressed="false" aria-label="أضف {e(p['name'])} للمفضلة" title="المفضلة">{ICONS['heart']}</button>
      <button class="icon-btn" type="button" data-cmp="{e(p['id'])}" aria-pressed="false" aria-label="أضف {e(p['name'])} للمقارنة" title="المقارنة">{ICONS['compare']}</button>
    </div>
  </div>
</article>"""

def category_tile(cat, depth, count=None):
    root = "../" * depth
    slug, name, icon, blurb = cat
    if count:
        n = '<span>%d منتج · %s</span>' % (count, e(blurb))
    else:
        n = '<span>%s</span>' % e(blurb)
    return f"""<a class="cat reveal" href="{root}{K.category_url(slug)}">
  <span class="cat-ico">{ICONS.get(icon, ICONS['shield'])}</span>
  <span><b>{e(name)}</b>{n}</span>
</a>"""

def toc_from(body):
    items = []
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", body, re.S):
        raw = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        anchor = "s%d" % (len(items) + 1)
        items.append((anchor, raw))
    return items

def add_h2_ids(body):
    counter = [0]
    def rep(m):
        counter[0] += 1
        return '<h2 id="s%d">%s</h2>' % (counter[0], m.group(1))
    return re.sub(r"<h2[^>]*>(.*?)</h2>", rep, body, flags=re.S)

def render_article(meta, pages, products):
    slug = meta["slug"]
    depth = 0
    root = "../" * depth
    path = K.url(meta)
    cat_slug = meta.get("category", "")
    cat_name = C.CATEGORY_NAMES.get(cat_slug, "")
    body = add_h2_ids(meta["body"])
    body, aff_note = aff_inject(body, K.url(meta), depth)
    toc = toc_from(meta["body"])
    by_slug = {p["slug"]: p for p in pages}
    related = [by_slug[s] for s in meta.get("related", []) if s in by_slug][:4]
    if not related:
        # fall back to same-category siblings so no article is a dead end
        related = [x for x in pages if x["type"] != "page" and x.get("category") == meta.get("category") and x["slug"] != slug][:4]
    cat_products = [p for p in products if p.get("category") == cat_slug][:3]
    ld = [{"@context": "https://schema.org", "@type": "Article",
           "headline": meta["title"], "description": meta.get("description", ""),
           "inLanguage": "ar", "datePublished": meta.get("date", "2026-12-25"),
           "dateModified": meta.get("updated", meta.get("date", "2026-12-25")),
           "author": ORG, "publisher": ORG,
           "image": C.SITE_URL + "/assets/img/og.png",
           "mainEntityOfPage": {"@type": "WebPage", "@id": K.abs_url(path)}}]
    bcl = [("index.html", "الرئيسية")]
    if cat_slug:
        bcl.append((K.category_url(cat_slug), cat_name))
    bcl.append((None, meta["title"]))
    ld.append(dict(crumb_ld(bcl), **{"@context": "https://schema.org"}))
    if meta.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage",
                   "mainEntity": [{"@type": "Question", "name": q["q"],
                                   "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in meta["faq"]]})
    decision_html = ""
    if meta.get("decision"):
        try:
            items = json.loads(meta["decision"]) if isinstance(meta["decision"], str) else meta["decision"]
        except Exception:
            items = []
        if items:
            decision_html = ('<div class="box accent decision"><h2 style="font-size:var(--fs-md);margin:0 0 10px">الخلاصة في %s سطور</h2><ul class="clean">%s</ul></div>'
                             % (str(len(items)).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')), "".join("<li>%s</li>" % e(x) for x in items)))
    toc_html = ""
    if len(toc) >= 3:
        toc_html = '<nav class="toc" aria-label="محتويات الدليل"><b>محتويات الدليل</b><ol>%s</ol></nav>' % \
            "".join('<li><a href="#%s">%s</a></li>' % (a, e(t)) for a, t in toc)
    faq_html = ""
    if meta.get("faq"):
        faq_html = '<div class="box faq" id="faq"><h2>أسئلة شائعة</h2>%s</div>' % \
            "".join('<h3>%s</h3><p>%s</p>' % (e(q["q"]), e(q["a"])) for q in meta["faq"])
    sources_html = ""
    if meta.get("sources"):
        lis = "".join(
            '<li><a href="%s" target="_blank" rel="noopener nofollow">%s</a> — تم الفحص: %s</li>'
            % (e(x.get("url", "")), e(x.get("label", "")), e(x.get("checked", "")))
            for x in meta["sources"] if x.get("url"))
        if lis:
            sources_html = ('<div class="box mt-3" id="sources"><h3>المصادر وتاريخ الفحص</h3>'
                            '<p class="small muted">مواصفات الموديلات والأرقام المنقولة في الدليل متاخدة من المصادر دي، وكل مصدر اتفتح واتفحص في التاريخ المكتوب جنبه. أي تقدير عملي مننا معلَّم بكلمة «تقدير عملي».</p>'
                            '<ul class="clean">%s</ul></div>' % lis)
    prevnext = ""
    same_cat = [x for x in pages if x["type"] != "page" and x.get("category") == cat_slug]
    idx = [i for i, x in enumerate(same_cat) if x["slug"] == slug]
    if idx and len(same_cat) > 1:
        i = idx[0]
        nxt = same_cat[(i + 1) % len(same_cat)]
        prv = same_cat[i - 1]
        prevnext = ('<nav class="prevnext" aria-label="تنقل بين الأدلة"><a class="card" href="%s"><span class="small muted">الدليل السابق</span><b>%s</b></a>'
                    '<a class="card" href="%s"><span class="small muted">الدليل التالي</span><b>%s</b></a></nav>'
                    % (K.url(prv), e(prv["title"]), K.url(nxt), e(nxt["title"])))
    rel_html = ""
    if related:
        rel_html = '<section class="section section--tight"><div class="section-head"><div><span class="eyebrow">كمل قراية</span><h2>أدلة ذات صلة</h2></div></div><div class="grid grid-2">%s</div></section>' % \
            "".join(article_card(r, depth, False) for r in related)
    prod_html = ""
    if cat_products:
        prod_html = '<section class="section section--tight"><div class="section-head"><div><span class="eyebrow">منتجات في نفس الفئة</span><h2>موديلات تستاهل تقارنها</h2></div><a class="link-arrow" href="%s">كل منتجات %s %s</a></div><div class="grid grid-3">%s</div></section>' % (
            K.category_url(cat_slug), e(cat_name), ICONS["arrow"], "".join(product_card(p, depth) for p in cat_products))
    aside_related = ""
    if related:
        aside_related = '<div class="aside-card"><h4>أدلة ذات صلة</h4><ul>%s</ul></div>' % \
            "".join('<li><a href="%s">%s</a></li>' % (K.url(r), e(r["title"])) for r in related[:5])
    TOOLS = {"air-conditioners": ("lab/air-conditioner.html", "حاسبة قدرة التكييف"),
             "washing-machines": ("lab/electricity.html", "حاسبة استهلاك الكهرباء"),
             "refrigerators": ("lab/electricity.html", "حاسبة استهلاك الكهرباء"),
             "water-heaters": ("lab/electricity.html", "حاسبة استهلاك الكهرباء"),
             "kitchen-appliances": ("lab/electricity.html", "حاسبة استهلاك الكهرباء"),
             "coffee-machines": ("lab/electricity.html", "حاسبة استهلاك الكهرباء"),
             "vacuum-cleaners": ("lab/electricity.html", "حاسبة استهلاك الكهرباء"),
             "cookers": ("lab/electricity.html", "حاسبة استهلاك الكهرباء")}
    tool_link = ""
    if cat_slug in TOOLS:
        tpath, tname = TOOLS[cat_slug]
        tool_link = ('<div class="aside-card"><h4>أداة تساعدك تقرر</h4><p class="small muted">%s — تحسبها بأرقامك إنت.</p>'
                     '<a class="btn btn--ghost btn--sm" href="%s%s">افتح الأداة</a></div>' % (e(tname), root, tpath))
    cat_link = ('<div class="aside-card"><h4>صفحة الفئة</h4><p class="small muted">كل موديلات %s بمواصفاتها ومصادرها.</p>'
                '<a class="btn btn--ghost btn--sm" href="%s%s">تصفح %s</a></div>' % (e(cat_name), root, K.category_url(cat_slug), e(cat_name))) if cat_slug else ""
    share = f"""<div class="row mt-3">
  <button class="btn btn--soft btn--sm" type="button" data-share aria-label="شارك الدليل">{ICONS['external']} شارك</button>
  <a class="btn btn--soft btn--sm" href="https://wa.me/?text={e(meta['title'])}%20{K.abs_url(path)}" target="_blank" rel="noopener">واتساب</a>
  <button class="btn btn--soft btn--sm" type="button" data-copy="{K.abs_url(path)}">انسخ الرابط</button>
</div>"""
    updated = meta.get("updated") or meta.get("date") or ""
    doc = head("%s | %s" % (meta["title"], C.BRAND), meta.get("description", C.DESCRIPTION),
               path, depth, ld, og_type="article") + header(depth, "", True) + f"""
<div class="reading-progress" aria-hidden="true"><i data-progress></i></div>
<article class="wrap narrow page-head">
  {crumbs(bcl[:-1] + [(None, meta['title'])], depth)}
  <h1>{e(meta['title'])}</h1>
  <div class="post-meta">
    <span class="badge">{e(cat_name or 'دليل شراء')}</span>
    <span>آخر تحديث: {ar_date(updated)}</span><span class="sep"></span>
    <span>{meta.get('read') or read_time(meta['body'])} دقائق قراءة</span><span class="sep"></span>
    <span>مبني على مواصفات المصنّعين</span>
  </div>
</article>
<div class="wrap article-layout section section--tight">
  <div>
    {decision_html}
    {toc_html}
    <div class="prose">{body}</div>
    {aff_note}
    {faq_html}
    {sources_html}
    {share}
    <div class="box warn mt-3"><h3>قبل ما تدفع</h3><p>الأسعار والتوفر بيتغيروا كل يوم، وإحنا مش بنكتب أرقام أسعار في المحتوى عن قصد. افتح صفحة المنتج على المتجر وشوف السعر النهائي والشحن والضمان قبل الشراء.</p></div>
  </div>
  <aside class="article-aside">
    {tool_link}
    {cat_link}
    {aside_related}
    <div class="aside-card"><h4>ابدأ من هنا</h4><ul>
      <li><a href="products.html">كل المنتجات المراجعة</a></li>
      <li><a href="compare.html">قارن بين منتجين</a></li>
      <li><a href="pages/methodology.html">إزاي بنقيّم المنتج؟</a></li>
    </ul></div>
  </aside>
</div>
{prod_html}
{rel_html}
""" + footer(depth) + scripts(depth, ("share",))
    return path, doc

def render_static_page(meta, pages, products):
    depth = 1
    path = K.url(meta)
    body = meta["body"]
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": meta["title"],
           "description": meta.get("description", ""), "inLanguage": "ar", "url": K.abs_url(path)},
          dict(ORG, **{"@context": "https://schema.org"})]
    if meta.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage",
                   "mainEntity": [{"@type": "Question", "name": q["q"],
                                   "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in meta["faq"]]})
    bcl = [("index.html", "الرئيسية"), (None, meta["title"])]
    faq_html = ""
    if meta.get("faq"):
        faq_html = '<div class="box faq" id="faq"><h2>أسئلة شائعة</h2>%s</div>' % "".join(
            '<h3>%s</h3><p>%s</p>' % (e(q["q"]), e(q["a"])) for q in meta["faq"])
    ld.append(dict(crumb_ld(bcl), **{"@context": "https://schema.org"}))
    doc = head("%s | %s" % (meta["title"], C.BRAND), meta.get("description", C.DESCRIPTION), path, depth, ld) + \
        header(depth, "", True) + f"""
<div class="wrap narrow page-head">
  {crumbs(bcl, depth)}
  <h1>{e(meta['title'])}</h1>
  {('<p class="lede">%s</p>' % e(meta['description'])) if meta.get('description') else ''}
</div>
<div class="wrap narrow section section--tight"><div class="prose">{body}</div>
{faq_html}</div>
""" + footer(depth) + scripts(depth, tuple(x.strip() for x in meta.get("scripts", "").split(",") if x.strip()))
    return path, doc

def compare_bar(depth):
    root = "../" * depth
    return f"""<div class="compare-bar" data-compare-bar>
  <div class="wrap">
    <span class="badge">المقارنة</span>
    <div class="picked" data-compare-picked></div>
    <a class="btn btn--sm" href="{root}compare.html">قارن الآن</a>
    <button class="btn btn--ghost btn--sm" type="button" data-compare-clear>تفريغ</button>
  </div>
</div>"""

def products_data_script(products):
    slim = []
    for p in products:
        slim.append({"id": p["id"], "slug": p["slug"], "name": p["name"], "brand": p.get("brand", ""),
                     "category": p.get("category", ""), "model": p.get("model", ""),
                     "summary": p.get("summary", ""), "tags": p.get("tags", []),
                     "specs_short": p.get("specs_short", []), "image": p.get("image", ""),
                     "rating": p.get("rating"), "badge": p.get("badge", ""),
                     "badge_class": p.get("badge_class", ""), "added": p.get("added", ""), "order": p.get("order", 99)})
    return '<script type="application/json" id="products-data">%s</script>' % json.dumps(slim, ensure_ascii=False, separators=(",", ":"))

def filter_bar(products, depth, active_cat="all"):
    root = "../" * depth
    brands = sorted({p.get("brand", "") for p in products if p.get("brand")})
    tags = sorted({t for p in products for t in (p.get("tags") or [])})[:8]
    cats = ['<button class="btn btn--soft btn--sm%s" type="button" data-filter="cat" data-value="all" aria-pressed="%s">الكل</button>' % (" is-on" if active_cat == "all" else "", "true" if active_cat == "all" else "false")]
    for slug, name, _i, _b in C.CATEGORIES:
        on = active_cat == slug
        cats.append('<button class="btn btn--soft btn--sm%s" type="button" data-filter="cat" data-value="%s" aria-pressed="%s">%s</button>' % (" is-on" if on else "", slug, "true" if on else "false", e(name)))
    brand_opts = "".join('<option value="%s">%s</option>' % (e(b), e(b)) for b in brands)
    tag_opts = "".join('<option value="%s">%s</option>' % (e(t), e(t)) for t in tags)
    return f"""<div class="filterbar">
  <div class="row" style="gap:8px;flex-wrap:wrap">{''.join(cats)}</div>
  <div class="row mt-2" style="gap:10px">
    <label class="sr-only" for="fq">ابحث في المنتجات</label>
    <input class="input" id="fq" type="search" placeholder="ابحث بالاسم أو الماركة أو الموديل…" data-product-search style="max-width:320px">
    <label class="sr-only" for="fb">الماركة</label>
    <select class="select" id="fb" data-filter="brand" style="max-width:200px">
      <option value="all">كل الماركات</option>{brand_opts}
    </select>
    <label class="sr-only" for="ft">نوع/خاصية</label>
    <select class="select" id="ft" data-filter="spec" style="max-width:200px">
      <option value="all">كل الأنواع</option>{tag_opts}
    </select>
    <label class="sr-only" for="fs">الترتيب</label>
    <select class="select" id="fs" data-product-sort style="max-width:210px">
      <option value="featured">الترتيب الموصى به</option>
      <option value="rating">الأعلى تقييمًا (لو متاح)</option>
      <option value="newest">الأحدث إضافة</option>
      <option value="name">أبجديًا</option>
    </select>
  </div>
</div>"""

def render_home(pages, products):
    depth = 0
    arts = sorted([p for p in pages if p["type"] != "page"], key=lambda x: x.get("date", ""), reverse=True)
    counts = {}
    for p in products:
        counts[p.get("category", "")] = counts.get(p.get("category", ""), 0) + 1
    ld = [dict(WEBSITE, **{"@context": "https://schema.org"}), dict(ORG, **{"@context": "https://schema.org"}),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": C.BRAND,
           "description": C.DESCRIPTION, "url": C.SITE_URL + "/", "inLanguage": "ar"}]
    featured = products[:6]
    prod_block = ""
    if featured:
        prod_block = f"""<section class="section" id="products"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">منتجات مراجعة</span><h2>موديلات حقيقية بمصادرها</h2>
  <p>كل بطاقة فيها المواصفات الأساسية ومصدرها وتاريخ التحقق — بدون أرقام أسعار ثابتة.</p></div>
  <a class="link-arrow" href="products.html">كل المنتجات {ICONS['arrow']}</a></div>
  <div class="grid grid-3">{''.join(product_card(p, depth) for p in featured)}</div>
</div></section>"""
    guides = arts[:6]
    guide_block = f"""<section class="section" id="guides"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">أدلة الشراء</span><h2>افهم المواصفة قبل ما تدفع</h2>
  <p>{len(arts)} دليل عربي مبني على مواصفات المصنّعين وتجارب المشترين، مش على إعلانات.</p></div>
  <a class="link-arrow" href="guides.html">كل الأدلة {ICONS['arrow']}</a></div>
  <div class="grid grid-3">{''.join(article_card(a, depth) for a in guides)}</div>
</div></section>"""
    cats = "".join(category_tile(c, depth, counts.get(c[0], 0)) for c in C.CATEGORIES)
    last_update = max([a.get("updated") or a.get("date") or "" for a in arts] or ["2026-12-25"])
    doc = head("%s — دليل شراء الأجهزة المنزلية في مصر" % C.BRAND, C.DESCRIPTION, "index.html", depth, ld) + header(depth, "index.html", True) + f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <span class="eyebrow">منصة شراء مستقلة · مصر</span>
      <h1>قرار الشراء الصح<br>يبدأ <em>قبل ما تدفع</em></h1>
      <p class="lede">بنفكّك مواصفات الأجهزة المنزلية اللي بتفرق فعلًا في الاستخدام اليومي — حمولة الغسالة، سعة الثلاجة، قدرة التكييف — ونقولك مين يناسبه المنتج وإيه اللي لازم تاخد بالك منه. بدون أسعار مختلقة وبدون «جربناه بنفسنا».</p>
      <div class="hero-search">{search_block(depth)}
        <div class="hint">اكتب اسم جهاز أو مشكلة («غسالة ٨ كيلو»، «تكييف ٣ حصان») وشوف الدليل والموديلات المرتبطة.</div>
      </div>
      <div class="hero-actions">
        <a class="btn" href="products.html">{ICONS['search']} تصفح المنتجات</a>
        <a class="btn btn--ghost" href="guides.html">ابدأ من الأدلة</a>
      </div>
      <div class="hero-stats">
        <div><b>{len(products)}</b><span>منتج بمصدر موثّق</span></div>
        <div><b>{len(arts)}</b><span>دليل شراء</span></div>
        <div><b>{ar_date(last_update)}</b><span>آخر تحديث للمحتوى</span></div>
      </div>
    </div>
    <aside class="hero-panel">
      <span class="scan-line" aria-hidden="true"></span>
      <h3>تشيك ليست سريعة قبل أي جهاز</h3>
      <p class="small">أربع أسئلة تحسم أغلب قرارات الشراء</p>
      <div class="stack">
        <div class="row" style="gap:10px;align-items:flex-start"><span class="cat-ico" style="width:30px;height:30px;border-radius:9px">{ICONS['check']}</span><div><b style="font-size:14px">المقاس الحقيقي</b><div class="small muted">المساحة عندك بتسمح؟ قيس المكان قبل السعة.</div></div></div>
        <div class="row" style="gap:10px;align-items:flex-start"><span class="cat-ico" style="width:30px;height:30px;border-radius:9px">{ICONS['check']}</span><div><b style="font-size:14px">الاستهلاك مش الاسم</b><div class="small muted">كفاءة الطاقة والإنفرتر أهم من رقم الحصان.</div></div></div>
        <div class="row" style="gap:10px;align-items:flex-start"><span class="cat-ico" style="width:30px;height:30px;border-radius:9px">{ICONS['check']}</span><div><b style="font-size:14px">قطع الغيار والضمان</b><div class="small muted">اسأل عن مركز الخدمة في محافظتك.</div></div></div>
        <div class="row" style="gap:10px;align-items:flex-start"><span class="cat-ico" style="width:30px;height:30px;border-radius:9px">{ICONS['check']}</span><div><b style="font-size:14px">السعر النهائي</b><div class="small muted">الشحن والتركيب والضمان بيغيروا الحساب.</div></div></div>
      </div>
      <a class="btn btn--ghost btn--sm mt-3" href="appliance-buying-mistakes.html">الأخطاء السبعة الشائعة</a>
    </aside>
  </div>
</section>
<div class="frieze" aria-hidden="true"></div>
<section class="section section--tight"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">خمس أقسام</span><h2>المنصة كلها في خريطة واحدة</h2>
  <p>كل قسم بيوصل لحاجة مختلفة: تعرف، تقارن، تحسب، وتقرر. اللي لسه بيتفتح مكتوب عليه «قيد الإنشاء» — مش بنعلن حاجة قبل ما تتختبر.</p></div></div>
  <div class="sections-map">
    <a class="sec-card" href="products.html"><span class="sec-card__n">٠١</span><h3>اكتشف المنتجات</h3><p>موديلات حقيقية بمواصفاتها ومصدرها وتاريخ التحقق، بفلترة بالفئة والماركة والمواصفة.</p></a>
    <a class="sec-card" href="radar.html"><span class="sec-card__n">٠٢</span><h3>رادار السوق</h3><p>الأكثر مشاهدة والأكثر بحثًا داخل الموقع بأرقام حقيقية، وقوائم المبيعات لما يبقى ليها مصدر متجر.</p></a>
    <a class="sec-card" href="compare.html"><span class="sec-card__n">٠٣</span><h3>المقارنات والأدلة</h3><p>قارن منتجين لثلاثة جنب بعض، واقرأ دليل الفئة قبل ما تختار.</p></a>
    <a class="sec-card" href="lab.html"><span class="sec-card__n">٠٤</span><h3>مختبر قبل ما تشتري</h3><p>٥ أدوات تفاعلية: استهلاك الكهرباء، قدرة التكييف، تكلفة التشغيل على ٥ سنين، سعر الوحدة، وحمولة الغسالة المناسبة لبيتك.</p></a>
    <a class="sec-card" href="appliance-buying-mistakes.html"><span class="sec-card__n">٠٥</span><h3>نصائح وقرارات</h3><p>أخطاء المشترين، الموسمية، وقرارات حسب الحالة — قبل ما تدفع.</p></a>
  </div>
</div></section>
<div class="frieze" aria-hidden="true"></div>
<section class="section section--tight"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">الفئات</span><h2>اختار نوع الجهاز</h2></div></div>
  <div class="grid grid-4">{cats}</div>
</div></section>
{prod_block}
{guide_block}
<section class="section"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">إزاي بنشتغل</span><h2>مصدر كل رقم في الصفحة</h2></div></div>
  <div class="grid grid-3">
    <div class="card"><h3>١. المواصفات من المصنّع</h3><p>بنقرأ صفحة المنتج الرسمية وصفحة أمازون مصر: الموديل، السعة، القدرة، الاستهلاك، الأبعاد. أي رقم في الدليل مصدره واحد من الاتنين.</p></div>
    <div class="card"><h3>٢. تجارب المشترين</h3><p>بنقرأ المراجعات الحقيقية ونستخرج منها المشاكل المتكررة (صوت، تسريب، خدمة ما بعد البيع) بدل ما نألفها.</p></div>
    <div class="card"><h3>٣. تحديث وتاريخ</h3><p>كل صفحة فيها تاريخ آخر تحديث. السعر مش بنكتبه لأنه بيتغير كل أسبوع — بنسيبك تفتح صفحة المتجر وتشوف السعر النهائي.</p></div>
  </div>
  <div class="stat-strip mt-4">
    <div class="stat"><b>٠</b><span>سعر مختلق</span></div>
    <div class="stat"><b>٠</b><span>مراجعة وهمية</span></div>
    <div class="stat"><b>١٠٠٪</b><span>مواصفات بمصدر</span></div>
    <div class="stat"><b>٢٠٢٦</b><span>آخر مراجعة للمحتوى</span></div>
  </div>
</div></section>
{compare_bar(depth)}
""" + footer(depth) + scripts(depth, ("share", "compare"))
    return "index.html", doc

def render_products_index(products):
    depth = 0
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "كل المنتجات",
           "url": K.abs_url("products.html"), "inLanguage": "ar", "description": "منتجات أجهزة منزلية بمواصفات حقيقية ومصادر."},
          {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": p["name"], "url": K.abs_url(K.product_url(p))}
              for i, p in enumerate(products[:50])]}]
    doc = head("كل المنتجات | %s" % C.BRAND, "منتجات أجهزة منزلية بمواصفات من المصنّع وتقييمات أمازون الحقيقية — غسالات، ثلاجات، تكييفات، بوتاجازات وأكثر.", "products.html", depth, ld) + header(depth, "products.html", True) + f"""
<div class="wrap page-head">
  {crumbs([("index.html", "الرئيسية"), (None, "المنتجات")], depth)}
  <h1>كل المنتجات</h1>
  <p class="lede">فلتر بالمقاس اللي يهمك، قارن بين موديلين، واحفظ اللي يعجبك. كل بطاقة بتوريك المواصفات الأساسية ومصدرها وتاريخ التحقق — والسعر على صفحة المتجر.</p>
</div>
<div class="wrap section section--tight">
  {filter_bar(products, depth)}
  <div class="row between mt-3"><span class="muted small"><b data-products-count>{len(products)}</b> منتج</span>
    <a class="link-arrow" href="compare.html">صفحة المقارنة {ICONS['arrow']}</a></div>
  <div class="grid grid-3 mt-2" data-products></div>
  <div class="box hidden" data-products-empty>مفيش منتجات مطابقة للفلاتر دي. جرّب تشيل فلتر أو تدوّر باسم تاني.</div>
  <noscript><div class="box warn">الفلاتر والبحث التفاعلي محتاجين JavaScript. لو مشغّلوش، <a href="guides.html">الأدلة</a> كلها متاحة كنصوص كاملة.</div></noscript>
</div>
{products_data_script(products)}
{compare_bar(depth)}
""" + footer(depth) + scripts(depth, ("products", "compare", "share"))
    return "products.html", doc


def _cat_content():
    import json as _json, os as _os
    p = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "content", "category-pages.json")
    try:
        with open(p, encoding="utf-8") as f:
            return _json.load(f)
    except Exception:
        return {}

def render_category(slug, products, pages):
    depth = 1
    name = C.CATEGORY_NAMES[slug]
    cat = next(c for c in C.CATEGORIES if c[0] == slug)
    plist = [p for p in products if p.get("category") == slug]
    arts = [a for a in pages if a["type"] != "page" and a.get("category") == slug]
    path = K.category_url(slug)
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": K.abs_url(path),
           "inLanguage": "ar", "description": "%s — مواصفات ومقارنات وأدلة شراء" % name},
          dict(crumb_ld([("index.html", "الرئيسية"), (None, name)]), **{"@context": "https://schema.org"})]
    if plist:
        ld.append({"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": p["name"], "url": K.abs_url(K.product_url(p))} for i, p in enumerate(plist)]})
    prod = ('<div class="grid grid-3 mt-3" data-products>%s</div>' % "".join(product_card(p, depth) for p in plist)) if plist else \
        '<div class="box"><h3>المنتجات في الفئة دي لسه بتتراجع</h3><p>الأدلة تحت جاهزة ومفيدة من دلوقتي. أول ما نخلص مراجعة موديلات %s هننشرها هنا بمواصفاتها ومصادرها.</p></div>' % e(name)
    guides = ('<div class="grid grid-2 mt-3">%s</div>' % "".join(article_card(a, depth) for a in arts)) if arts else ""
    cc = _cat_content().get(slug, {})
    crit = cc.get("criteria", [])
    criteria_block = '<div class="grid grid-2">%s</div>' % "".join(
        '<div class="card"><h3>%s</h3><p>%s</p></div>' % (e(c["t"]), e(c["d"])) for c in crit) if crit else ""
    tool = cc.get("tool")
    tool_block = ('<div class="box accent"><h3>جرّب الأداة قبل القرار</h3><p>%s</p><a class="btn btn--sm mt-2" href="../%s">افتح الأداة</a></div>' % (e(tool[1]), e(tool[0]))) if tool else ""
    faq = cc.get("faq", [])
    faq_block = ""
    if faq:
        faq_block = '<div class="wrap section section--tight"><div class="section-head"><div><span class="eyebrow">أسئلة متكررة</span><h2>أسئلة بتتكرر عن %s</h2></div></div><div class="faq">%s</div></div>' % (
            e(name), "".join('<details class="faq-item"><summary>%s</summary><div class="faq-a">%s</div></details>' % (e(f["q"]), e(f["a"])) for f in faq))
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faq]})
    doc = head("%s: مواصفات ومقارنات وأدلة شراء | %s" % (name, C.BRAND),
               "%s — %s. مواصفات حقيقية من المصنّع، مقارنات، ومين يناسبه، بدون أسعار مختلقة." % (name, cat[3]),
               path, depth, ld) + header(depth, "products.html", True) + f"""
<div class="wrap page-head">
  {crumbs([("index.html", "الرئيسية"), ("products.html", "المنتجات"), (None, name)], depth)}
  <h1>{e(name)}</h1>
  <p class="lede">{e(cat[3])}. بنقارن المواصفات اللي بتفرق في البيت المصري، وبنقولك إيه اللي تاخد بالك منه قبل الشراء.</p>
</div>
<div class="wrap section section--tight">
  <div class="section-head"><div><span class="eyebrow">قبل ما تختار</span><h2>المواصفات اللي بتفرق فعلًا في {e(name)}</h2>
  <p>دي المعايير اللي بنرتب عليها قرار الشراء — من غير أرقام من عندنا. أي رقم في المواصفات مصدره صفحة المصنّع.</p></div></div>
  {criteria_block}
</div>
<div class="wrap section section--tight">
  <div class="section-head"><div><span class="eyebrow">منتجات</span><h2>موديلات في {e(name)}</h2></div><a class="link-arrow" href="../products.html">كل الفئات {ICONS['arrow']}</a></div>
  {prod}
</div>
{tool_block}
{'<div class="wrap section section--tight"><div class="section-head"><div><span class="eyebrow">أدلة</span><h2>اقرا قبل ما تختار</h2></div></div>' + guides + '</div>' if guides else ''}
{faq_block}
{products_data_script(plist)}
{compare_bar(depth)}
""" + footer(depth) + scripts(depth, ("products", "compare", "share"))
    return path, doc

def amazon_url(p):
    base = p.get("amazon_url") or ("https://%s/s?k=%s" % (C.AMAZON_DOMAIN, p.get("name", "").replace(" ", "+")))
    if C.AFFILIATE_TAG:
        sep = "&" if "?" in base else "?"
        base = base + sep + "tag=" + C.AFFILIATE_TAG
    return base

def render_product(p, products, pages):
    depth = 1
    buy, buy_note = aff_for_slug(p["slug"], depth)
    cmp_links = ""
    peers = [q for q in products if q.get("category") == p.get("category") and q["slug"] != p["slug"]]
    if peers:
        links = []
        for q in peers:
            a, b = (p, q) if p.get("order", 99) <= q.get("order", 99) else (q, p)
            links.append('<a class="btn btn--ghost btn--sm" href="../%s">قارن مع %s</a>' % (e(compare_slug(a, b)), e(q["name"])))
        cmp_links = '<h3 class="mt-3">قارن قبل ما تقرر</h3><div class="row" style="gap:8px;flex-wrap:wrap">%s</div>' % "".join(links)
    root = "../"
    path = K.product_url(p)
    name = p["name"]
    cat_name = C.CATEGORY_NAMES.get(p.get("category", ""), "")
    cat_slug = p.get("category", "")
    related = [x for x in products if x.get("category") == cat_slug and x["id"] != p["id"]][:3]
    guides = [a for a in pages if a["type"] != "page" and a.get("category") == cat_slug][:2]
    # Product rich results need offers (price + availability). We publish no price without an
    # official, dated source, so Product is emitted only when a verified price exists; otherwise
    # the page carries WebPage + Breadcrumb only rather than a Product that can never qualify.
    if p.get("price") and p.get("price_source"):
        ld = [{"@context": "https://schema.org", "@type": "Product",
               "name": name, "brand": {"@type": "Brand", "name": p.get("brand", "")},
               "model": p.get("model", ""), "description": p.get("summary", ""),
               "image": C.SITE_URL + "/" + p["image"] if p.get("image") else C.SITE_URL + "/assets/img/og.png",
               "url": K.abs_url(path), "category": cat_name,
               "offers": {"@type": "Offer", "price": p["price"], "priceCurrency": "EGP",
                          "availability": "https://schema.org/" + p.get("availability", "InStock"),
                          "url": p["price_source"], "priceValidUntil": p.get("price_checked", "")},
               "isRelatedTo": [{"@type": "Product", "name": x["name"]} for x in related]}]
    else:
        ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": name,
               "url": K.abs_url(path), "description": p.get("summary", ""),
               "inLanguage": "ar"}]
    ld.append(dict(crumb_ld([("index.html", "الرئيسية"), (K.category_url(cat_slug), cat_name), (None, name)]),
                   **{"@context": "https://schema.org"}))
    specs_rows = "".join("<tr><th>%s</th><td>%s</td></tr>" % (e(k), e(v)) for k, v in (p.get("specs") or {}).items())
    pros = "".join("<li>%s</li>" % e(x) for x in (p.get("pros") or []))
    cons = "".join("<li>%s</li>" % e(x) for x in (p.get("cons") or []))
    sources = "".join('<li><a href="%s" target="_blank" rel="noopener nofollow">%s</a> — تم التحقق: %s</li>' %
                      (e(s["url"]), e(s["label"]), e(s.get("checked", ""))) for s in (p.get("sources") or []))
    rating = ""
    if p.get("rating"):
        r = p["rating"]
        rating = f"""<div class="box accent"><h3>تقييم المشترين</h3>
<p><b style="font-size:22px">{e(r['value'])} من ٥</b> <span class="stars" aria-hidden="true">★★★★★</span> — من {e(r['count'])} تقييم على {e(r.get('source','Amazon.eg'))}، بتاريخ {e(r.get('checked',''))}.</p>
<p class="small muted">ده تقييم المتجر نفسه، منسوب لمصدره، ومش تقييم من الموقع ولا تقييم مستقل مننا. بيتغير مع الوقت.</p></div>"""
    ims = p.get("image_source") or {}
    media = ('<figure class="product-figure"><img src="%s%s" alt="%s" width="%d" height="%d" decoding="async">'
             '<figcaption class="img-credit">%s — <a href="%s" target="_blank" rel="noopener nofollow">%s</a> · تاريخ السحب: %s</figcaption></figure>'
             % (root, p["image"], e(name), int(p.get("image_w") or 600), int(p.get("image_h") or 450),
                e(ims.get("label", "صورة المنتج")), e(ims.get("page", "#")), e(ims.get("page", "").replace("https://", "").split("/")[0]),
                e(ims.get("checked", "")))) if p.get("image") else '<div class="ph">صورة المنتج — مش متوفرة</div>'
    doc = head("%s — %s | %s" % (name, p.get("brand", ""), C.BRAND), (p.get("summary") or "")[:155], path, depth, ld,
               og_type="product", image=p.get("image")) + header(depth, "products.html", True) + f"""
<div class="wrap page-head">
  {crumbs([("index.html", "الرئيسية"), ("products.html", "المنتجات"), (K.category_url(cat_slug), cat_name), (None, name)], depth)}
</div>
<div class="wrap section section--tight">
  <div class="hero-grid" style="align-items:start">
    <div>
      <span class="eyebrow">{e(p.get('brand',''))}{' · ' + e(p.get('model','')) if p.get('model') else ''}</span>
      <h1>{e(name)}</h1>
      <p class="lede">{e(p.get('summary',''))}</p>
      <div class="product-specs">{''.join('<span class="spec">%s</span>' % e(s) for s in (p.get('specs_short') or []))}</div>
      <div class="row mt-3">
        <a class="btn" href="{(p.get('sources') or [{}])[0].get('url','#')}" target="_blank" rel="noopener nofollow">صفحة المنتج عند المصنّع {ICONS['external']}</a>
        <button class="btn btn--soft" type="button" data-fav="{e(p['id'])}" aria-pressed="false">{ICONS['heart']} المفضلة</button>
        <button class="btn btn--soft" type="button" data-cmp="{e(p['id'])}" aria-pressed="false">{ICONS['compare']} المقارنة</button>
      </div>
      <p class="small muted mt-1">المواصفات دي منسوبة لمصدرها بتاريخ محدد. السعر مش مكتوب هنا لأنه بيتغير — بنسيبك تشوفه من المتجر لحظة الشراء.</p>
    </div>
    <div class="hero-panel" style="padding:14px">{media}</div>
  </div>
</div>
<div class="wrap article-layout section section--tight">
  <div>
    {rating}
    <h2>المواصفات</h2>
    <div class="prose"><table>{specs_rows}</table></div>
    <div class="grid grid-2 mt-3">
      <div class="box accent"><h3>المميزات</h3><ul>{pros or '<li>لسه بتتجمع من المراجعات الحقيقية.</li>'}</ul></div>
      <div class="box warn"><h3>خد بالك من</h3><ul>{cons or '<li>لسه بتتجمع من المراجعات الحقيقية.</li>'}</ul></div>
    </div>
    <div class="box"><h3>لمين يناسب؟</h3><p>{e(p.get('best_for',''))}</p>
      <h3 class="mt-2">إيه اللي تتأكد منه قبل الشراء؟</h3><p>{e(p.get('watch_out',''))}</p>
      {buy}{cmp_links}
      {buy_note}</div>
    <div class="box"><h3>المصادر وتاريخ التحقق</h3><ul>{sources or '<li>لسه مفيش مصدر مسجل لهذا المنتج.</li>'}</ul>
      <p class="small muted">لو لقيت رقم مختلف على صفحة المصنّع أو أمازون، الصفحة اللي عليها المصدر هي المرجع.</p></div>
  </div>
  <aside class="article-aside">
    {('<div class="aside-card"><h4>منتجات تقارنها</h4><ul>' + ''.join('<li><a href="%s%s">%s</a></li>' % (root, K.product_url(x), e(x['name'])) for x in related) + '</ul></div>') if related else ''}
    {('<div class="aside-card"><h4>أدلة مرتبطة</h4><ul>' + ''.join('<li><a href="%s%s">%s</a></li>' % (root, K.url(a), e(a['title'])) for a in guides) + '</ul></div>') if guides else ''}
    <div class="aside-card"><h4>الإفصاح</h4><p class="small muted">الموقع مشارك في برنامج أمازون مصر للتسويق بالعمولة. زرار «شوف السعر على أمازون» رابط عمولة — بناخد عمولة من أمازون لو اشتريت، والسعر اللي بتدفعه مش بيتغير.</p><p class="small"><a href="{root}pages/disclosure.html">اقرا الإفصاح كامل</a></p></div>
  </aside>
</div>
{('<section class="section section--tight"><div class="wrap"><div class="section-head"><div><span class="eyebrow">في نفس الفئة</span><h2>موديلات تانية</h2></div></div><div class="grid grid-3">' + ''.join(product_card(x, depth) for x in related) + '</div></div></section>') if related else ''}
{compare_bar(depth)}
""" + footer(depth) + scripts(depth, ("compare", "share"))
    return path, doc

def render_guides(pages):
    depth = 0
    arts = sorted([p for p in pages if p["type"] != "page"], key=lambda x: x.get("date", ""), reverse=True)
    groups = {}
    for a in arts:
        groups.setdefault(a.get("category", ""), []).append(a)
    blocks = ""
    for slug, name, _i, _b in C.CATEGORIES:
        if slug in groups:
            blocks += '<div class="mt-4"><div class="row between"><h2 style="font-size:var(--fs-lg);margin:0">%s</h2><a class="link-arrow small" href="%s">الفئة %s</a></div><div class="grid grid-3 mt-2">%s</div></div>' % (
                e(name), K.category_url(slug), ICONS["arrow"], "".join(article_card(a, depth, False) for a in groups[slug]))
    rest = [a for a in arts if not a.get("category")]
    if rest:
        blocks += '<div class="mt-4"><h2 style="font-size:var(--fs-lg)">أدلة تانية</h2><div class="grid grid-3 mt-2">%s</div></div>' % "".join(article_card(a, depth, False) for a in rest)
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "أدلة الشراء",
           "url": K.abs_url("guides.html"), "inLanguage": "ar"}]
    doc = head("أدلة الشراء — %d دليل | %s" % (len(arts), C.BRAND),
               "كل أدلة الشراء: غسالات، ثلاجات، تكييفات، بوتاجازات، أجهزة مطبخ وسخانات. مواصفات بمصدر وبدون أسعار مختلقة.",
               "guides.html", depth, ld) + header(depth, "guides.html", True) + f"""
<div class="wrap page-head">
  {crumbs([("index.html", "الرئيسية"), (None, "الأدلة")], depth)}
  <h1>أدلة الشراء</h1>
  <p class="lede">{len(arts)} دليل مرتبين بالفئة. كل دليل بيشرح المواصفة، وإيه اللي يفرق في الاستخدام اليومي، والأسئلة اللي لازم تسألها للبائع.</p>
  {search_block(depth, "ابحث في الأدلة…")}
</div>
<div class="wrap section section--tight">{blocks}</div>
""" + footer(depth) + scripts(depth, ("share",))
    return "guides.html", doc

def render_search():
    depth = 0
    doc = head("البحث | %s" % C.BRAND, "ابحث في منتجات وأدلة قبل ما تشتري.", "search.html", depth, [], noindex=True) + \
        header(depth, "", True) + f"""
<div class="wrap narrow page-head">
  {crumbs([("index.html", "الرئيسية"), (None, "البحث")], depth)}
  <h1>البحث</h1>
  <p class="lede">اكتب اسم جهاز، ماركة، أو مشكلة بتواجهها قبل الشراء.</p>
  {search_block(depth)}
</div>
<div class="wrap narrow section section--tight">
  <div data-search-page-results></div>
</div>
""" + footer(depth) + scripts(depth, ("search-page", "share"))
    return "search.html", doc

def render_compare(products):
    depth = 0
    pairs = compare_pairs(products)
    ready = ""
    if pairs:
        _links = ['<a href="%s"><b>%s</b><small>مقارنة مواصفة بمواصفة</small></a>' % (compare_slug(a, b), e("%s ↔ %s" % (a["name"], b["name"])))
                  for a, b in pairs]
        _first, _rest = _links[:20], _links[20:]
        _body = "".join(_first)
        if _rest:
            # كل الروابط تفضل في الـHTML (زواحف جوجل تشوفها)، والمخفي بيظهر بزرار
            _body += ('<div class="cmp-ready-more" id="cmp-more" hidden>%s</div>'
                      '<div class="row mt-2" style="justify-content:center"><button class="btn btn--ghost" type="button" data-cmp-more>شوف المزيد (%d)</button></div>'
                      % ("".join(_rest), len(_rest)))
        ready = '<div class="section-head"><div><span class="eyebrow">جاهزة</span><h2>مقارنات جاهزة</h2><p>مقارنات مبنية على منتجات عندنا فعلاً، مواصفة بمواصفة، بمصادرها.</p></div></div><div class="cmp-ready">%s</div>' % _body
    doc = head("المقارنة | %s" % C.BRAND, "قارن بين منتجات الأجهزة المنزلية مواصفة بمواصفة.", "compare.html", depth, [], noindex=True) + \
        header(depth, "compare.html", True) + f"""
<div class="wrap page-head">
  {crumbs([("index.html", "الرئيسية"), (None, "المقارنة")], depth)}
  <h1>قارن منتجين أو أكثر</h1>
  <p class="lede">اختار لحد ٤ منتجات من <a href="products.html">صفحة المنتجات</a> واضغط أيقونة المقارنة، وهتلاقيهم هنا جنب بعض مواصفة بمواصفة.</p>
</div>
<div class="wrap section section--tight">
  {ready}
  <div data-compare-table></div>
  <div class="box hidden" data-compare-empty><h3>مفيش منتجات مختارة</h3><p>افتح <a href="products.html">صفحة المنتجات</a> وضيف اللي تحب تقارنه من أيقونة المقارنة في كل بطاقة.</p></div>
</div>
{compare_bar(depth)}
""" + footer(depth) + scripts(depth, ("compare", "share"))
    return "compare.html", doc

def render_favorites(products):
    depth = 0
    doc = head("المفضلة | %s" % C.BRAND, "المنتجات اللي حفظتها على جهازك.", "favorites.html", depth, [], noindex=True) + \
        header(depth, "favorites.html", True) + f"""
<div class="wrap page-head">
  {crumbs([("index.html", "الرئيسية"), (None, "المفضلة")], depth)}
  <h1>المفضلة</h1>
  <p class="lede">المنتجات اللي حفظتها محفوظة على المتصفح ده. لما تعمل حساب، المفضلة بتتزامن مع حسابك.</p>
</div>
<div class="wrap section section--tight">
  <div class="grid grid-3" data-favorites></div>
  <div class="box hidden" data-favorites-empty><h3>لسه مفيش حاجة في المفضلة</h3><p>اضغط أيقونة القلب في أي منتج، وهتلاقيه هنا.</p><a class="btn btn--sm mt-2" href="products.html">تصفح المنتجات</a></div>
</div>
""" + footer(depth) + scripts(depth, ("compare", "share"))
    return "favorites.html", doc

def render_404():
    depth = 0
    doc = head("الصفحة غير موجودة | %s" % C.BRAND, "الصفحة اللي بتدور عليها مش موجودة.", "404.html", depth, [], noindex=True) + \
        header(depth, "", True) + f"""
<div class="wrap narrow section center" style="padding-top:12vh">
  <span class="eyebrow" style="justify-content:center">404</span>
  <h1>الصفحة دي مش موجودة</h1>
  <p class="lede">يمكن الرابط اتغير أو الصفحة اتشالت. جرّب من هنا:</p>
  <div class="row" style="justify-content:center">
    <a class="btn" href="index.html">الرئيسية</a>
    <a class="btn btn--ghost" href="products.html">المنتجات</a>
    <a class="btn btn--ghost" href="guides.html">الأدلة</a>
  </div>
  <div class="mt-4" style="max-width:520px;margin-inline:auto">{search_block(depth)}</div>
</div>
""" + footer(depth) + scripts(depth)
    return "404.html", doc



def _radar_data():
    import json as _json, os as _os
    p = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "content", "radar.json")
    try:
        with open(p, encoding="utf-8") as f:
            return _json.load(f)
    except Exception:
        return {"lists": [], "captured_at": "", "note": ""}

def render_radar(products, pages):
    """Market radar v1: two lists from our own site data (real), two lists honestly marked as pending
    because a sales/growth ranking needs a retailer source with a date, and we do not invent one."""
    depth = 0
    arts = [p for p in pages if p["type"] != "page"]
    amap = {}
    for a in arts:
        url = a["slug"] + ".html"
        amap["path:" + url] = {"u": url, "n": a.get("title", a["slug"])}
    pmap = {}
    for p in products:
        pmap[p["id"]] = {"u": "products/%s.html" % p["slug"], "n": p["name"]}
    pmap["path:products.html"] = {"u": "products.html", "n": "كل المنتجات"}
    pmap["path:guides.html"] = {"u": "guides.html", "n": "كل الأدلة"}
    pmap["path:index.html"] = {"u": "index.html", "n": "الرئيسية"}
    amap.update(pmap)
    import json as _json
    map_js = '<script>window.QMT_RADAR_MAP=%s;</script>' % _json.dumps(amap, ensure_ascii=False)

    rd = _radar_data()
    lists_html = ""
    for L in rd.get("lists", []):
        rows = []
        for i, it in enumerate(L.get("items", []), 1):
            t = it.get("title", "")
            short = t if len(t) <= 78 else t[:76].rstrip() + "…"
            rows.append('<tr><td class="rk">%d</td><td><span title="%s">%s</span></td><td>%s</td></tr>' % (
                i, e(t), e(short), e(it.get("brand") or "مش متوفر")))
        lists_html += f"""<div class="card radar-src">
  <div class="radar-src__head"><h3>{e(L.get('category_name',''))}</h3>
  <a class="link-arrow" href="{e(L.get('source_url',''))}" target="_blank" rel="noopener">المصدر: {e(L.get('source_name',''))} {ICONS['arrow']}</a></div>
  <p class="muted" style="font-size:13px">ترتيب الشعبية كما يعرضه المتجر وقت السحب ({e(rd.get('captured_at',''))}). السبب في ظهور كل صف: {e(L.get('why',''))}.</p>
  <div class="table-scroll"><table class="admin-table radar-table"><thead><tr><th>#</th><th>اسم المنتج كما في المتجر</th><th>الماركة</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
</div>"""
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "رادار السوق",
           "description": "قوائم الأكثر بحثًا والأكثر مشاهدة داخل الموقع، بمصادرها وتاريخ تحديثها.",
           "url": C.SITE_URL + "/radar.html", "inLanguage": "ar"},
          dict(ORG, **{"@context": "https://schema.org"})]
    body = f"""<section class="section section--tight"><div class="wrap">
  <nav class="crumbs" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a> <span>/</span> <span>رادار السوق</span></nav>
  <span class="eyebrow">القسم ٢</span>
  <h1>رادار السوق</h1>
  <p class="lede">أربع قوائم مختلفة، وكل واحدة ليها معنى مختلف. إحنا بنفصل بينهم بوضوح: «الأكثر مشاهدة» و«الأكثر بحثًا» أرقام من موقعنا نفسه، و«الأكثر مبيعًا» لازم ييجي من قائمة متجر بمصدرها وتاريخها — ومش بنخترع أرقام مبيعات.</p>
  <div class="row" style="gap:8px;flex-wrap:wrap;margin-top:14px">
    <button class="btn btn--sm btn--ghost" type="button" data-radar-days="7">٧ أيام</button>
    <button class="btn btn--sm btn--ghost is-on" type="button" data-radar-days="30">٣٠ يوم</button>
    <button class="btn btn--sm btn--ghost" type="button" data-radar-days="90">٩٠ يوم</button>
    <span class="muted" style="font-size:12.5px">آخر تحديث: <span data-radar-stamp>—</span> · إجمالي زيارات الفترة: <b data-radar-views>—</b></span>
  </div>
</div></section>
<div class="frieze" aria-hidden="true"></div>
<section class="section section--tight"><div class="wrap">
  <div class="radar-grid" data-radar>
    <div>
      <h2>الأكثر مشاهدة داخل الموقع</h2>
      <p class="muted" style="font-size:13.5px">صفحات موقعنا اللي الناس فتحوها أكتر في الفترة المختارة. دي مش بيانات مبيعات — دي سلوك زوار الموقع.</p>
      <ol class="radar-list" data-radar-pages><li class="radar-empty">بيتحمّل…</li></ol>
    </div>
    <div>
      <h2>الأكثر نقرًا من صفحات المنتجات</h2>
      <p class="muted" style="font-size:13.5px">المنتجات اللي الناس ضغطوا عليها أكتر عشان يشوفوا تفاصيلها.</p>
      <ol class="radar-list" data-radar-products><li class="radar-empty">بيتحمّل…</li></ol>
    </div>
    <div>
      <h2>الأكثر بحثًا داخل الموقع</h2>
      <p class="muted" style="font-size:13.5px">الكلمات اللي الناس كتبتها في بحث الموقع. دي أقوى إشارة عندنا على اللي الناس بتدور عليه فعلًا في مصر.</p>
      <ol class="radar-list" data-radar-searches><li class="radar-empty">بيتحمّل…</li></ol>
    </div>
    <div>
      <h2>الأكثر مبيعًا</h2>
      <div class="radar-soon"><b>لسه مش منشور — والسبب مكتوب.</b><br>
      المتاجر المصرية بتنشر «ترتيب الشعبية» مش أرقام مبيعات. عشان كده إحنا منزلين قائمة الشعبية بمصدرها تحت، ومسمّينها باسمها الصح — ومش بنسمي ترتيب شعبية «مبيعات» ولا بنحوّل «الأكثر بحثًا» لمبيعات.</div>
      <h2 style="margin-top:18px">الأكثر نموًا في الاهتمام</h2>
      <div class="radar-soon"><b>قيد الجمع.</b><br>
      النمو محتاج مقارنة فترتين على نفس المصدر. هنستخدم مؤشر اهتمام البحث (اقتراحات البحث) ونكتبه صريح كـ«مؤشر اهتمام» مش أرقام بحث.</div>
    </div>
  </div>
</div></section>
<div class="frieze" aria-hidden="true"></div>
<section class="section section--tight"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">قوائم بمصدرها</span><h2>الأكثر شعبية على المتاجر — بمصدره وتاريخه</h2>
  <p>اللي تحت مش تقديرات: دي أسماء المنتجات زي ما هي مكتوبة على المتجر، بنفس ترتيب الشعبية اللي المتجر بيعرضه، ومكتوب تاريخ السحب. الأسعار مش منقولة لأنها بتتغير كل يوم.</p></div></div>
  {lists_html}
  <p class="hint mt-3">{e(rd.get('note',''))}</p>
</div></section>
<div class="frieze" aria-hidden="true"></div>
<section class="section"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">المنهجية</span><h2>إزاي بنبني كل قائمة</h2></div></div>
  <div class="grid grid-3">
    <div class="card"><h3>أرقام من عندنا</h3><p>الزيارات والبحث واستخدام الأدوات بتتسجل في نظام إحصاءات بسيط على موقعنا: بدون كوكيز، بدون تخزين IP أو بيانات شخصية. الأرقام المعروضة مجاميع بس.</p></div>
    <div class="card"><h3>أرقام من متجر</h3><p>لما نضيف قائمة مبيعات، كل صف هيكون مكتوب جنبه: اسم المتجر، رابط الصفحة، وتاريخ سحب البيانات. ومكتوب إنه ترتيب متجر واحد مش السوق كله.</p></div>
    <div class="card"><h3>اللي مش متوفر</h3><p>أي خانة مش عندنا مصدر ليها بتتكتب «مش متوفر». مفيش ترتيب مخترع ولا تقييم ملفق ولا سعر من الخيال.</p></div>
  </div>
</div></section>
""" + map_js
    doc = head("رادار السوق — الأكثر بحثًا والأكثر مشاهدة | %s" % C.BRAND,
               "رادار سوق قبل ما تشتري: الأكثر مشاهدة داخل الموقع، الأكثر بحثًا، وقوائم المبيعات بمصادرها — بدون أرقام مختلقة.",
               "radar.html", depth, ld) + header(depth, "radar.html", True) + body + footer(depth) + scripts(depth, ("radar",))
    return "radar.html", doc


def compare_pairs(products):
    """All same-category pairs we can compare from real product data."""
    by_cat = {}
    for p in products:
        by_cat.setdefault(p.get("category"), []).append(p)
    pairs = []
    for cat, items in by_cat.items():
        items = sorted(items, key=lambda x: x.get("order", 99))
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                pairs.append((items[i], items[j]))
    return pairs


def compare_slug(a, b):
    """Canonical, order-independent compare URL: sort by slug so every link to the same
    pair resolves to the one generated page (order/ties used to produce two different URLs)."""
    x, y = sorted([a["slug"], b["slug"]])
    return "compare/%s-vs-%s.html" % (x, y)


def render_compare_page(a, b, products, compact_title=False):
    depth = 1
    path = compare_slug(a, b)
    cat = C.CATEGORY_NAMES.get(a.get("category"), "")
    keys = []
    for p in (a, b):
        for k in (p.get("specs") or {}):
            if k not in keys:
                keys.append(k)
    rows = []
    diffs = 0
    for k in keys:
        va = (a.get("specs") or {}).get(k, "—")
        vb = (b.get("specs") or {}).get(k, "—")
        same = va == vb
        if not same:
            diffs += 1
        rows.append('<tr class="%s"><th>%s</th><td>%s</td><td>%s</td></tr>' % (
            "" if not same else "same", e(k), e(va), e(vb)))
    def col(p, cls, title):
        items = p.get(cls) or []
        if not items:
            return ""
        return '<div class="cmp-col"><h3>%s — %s</h3><ul>%s</ul></div>' % (e(title), e(p["name"]), "".join("<li>%s</li>" % e(i) for i in items))
    sources = []
    for p in (a, b):
        for src in (p.get("sources") or []):
            if isinstance(src, dict):
                u = src.get("url", "")
                sources.append('<li><a href="%s" target="_blank" rel="noopener">%s</a> — %s</li>' % (e(u), e(p["name"]), e(src.get("label") or src.get("note") or "صفحة المصنّع")))
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": "مقارنة %s و%s" % (a["name"], b["name"]),
           "url": K.abs_url(path), "inLanguage": "ar"},
          dict(crumb_ld([("index.html", "الرئيسية"), ("compare.html", "المقارنة"), (None, "مقارنة %s و%s" % (a["name"], b["name"]))]), **{"@context": "https://schema.org"})]
    body = f"""<div class="wrap page-head">
  {crumbs([("index.html", "الرئيسية"), ("compare.html", "المقارنة"), (None, "مقارنة")], depth)}
  <span class="eyebrow">{e(cat)}</span>
  <h1>مقارنة {e(a['name'])} و{e(b['name'])}</h1>
  <p class="lede">مقارنة مواصفة بمواصفة على اللي منشور من المصنّع. الفروق المتاحة: {diffs} مواصفة. مفيش «فايز مطلق» هنا — كل واحد أنسب لحالة استخدام مختلفة، والاختيار بيعتمد على احتياجك إنت.</p>
  <div class="row" style="gap:10px;flex-wrap:wrap;margin-top:14px">
    <button class="btn btn--ghost btn--sm" type="button" data-share-compare>شارك المقارنة برابط</button>
    <a class="btn btn--ghost btn--sm" href="../compare.html">قارن منتجات تانية</a>
  </div>
  <div class="form-msg" data-share-msg role="status" aria-live="polite"></div>
</div>
<div class="wrap section section--tight">
  <div class="table-scroll"><table class="cmp-table">
    <thead><tr><th>المواصفة</th><th><a href="../{e(K.product_url(a))}">{e(a['name'])}</a></th><th><a href="../{e(K.product_url(b))}">{e(b['name'])}</a></th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table></div>
  <p class="hint mt-2">الصفوف اللي فيها اختلاف واضحة، والصفوف المتطابقة باهتة. «—» معناها إن المواصفة مش منشورة على صفحة المصنّع — مش إنها غير موجودة.</p>
</div>
<div class="wrap section section--tight">
  <div class="grid grid-2">
    {col(a, 'pros', 'مميزات')}
    {col(a, 'cons', 'خد بالك')}
    {col(b, 'pros', 'مميزات')}
    {col(b, 'cons', 'خد بالك')}
  </div>
</div>
<div class="wrap section section--tight">
  <div class="section-head"><div><span class="eyebrow">القرار</span><h2>مين يناسبه إيه</h2></div></div>
  <div class="grid grid-2">
    <div class="card"><h3>{e(a['name'])}</h3><p><b>يناسب:</b> {e(a.get('best_for') or 'مش محدد')}</p><p><b>خد بالك:</b> {e(a.get('watch_out') or 'راجع الأبعاد والضمان قبل الشراء')}</p><a class="link-arrow" href="../{e(K.product_url(a))}">صفحة المنتج {ICONS['arrow']}</a></div>
    <div class="card"><h3>{e(b['name'])}</h3><p><b>يناسب:</b> {e(b.get('best_for') or 'مش محدد')}</p><p><b>خد بالك:</b> {e(b.get('watch_out') or 'راجع الأبعاد والضمان قبل الشراء')}</p><a class="link-arrow" href="../{e(K.product_url(b))}">صفحة المنتج {ICONS['arrow']}</a></div>
  </div>
</div>
<div class="wrap section section--tight">
  <div class="section-head"><div><span class="eyebrow">المصادر</span><h2>كل رقم هنا ليه مصدر</h2></div></div>
  <ul class="src-list">{''.join(sources) or '<li>المواصفات من صفحات المصنّع الرسمية — راجع صفحة كل منتج.</li>'}</ul>
</div>"""
    from collections import Counter as _C
    _models = _C(((p.get("model") or "").strip()) for p in products)
    def _cmp_key(p):
        m = (p.get("model") or "").strip()
        if m and _models[m] == 1:
            return m
        nm = (p.get("name") or "").strip()
        if "—" in nm:
            tail = nm.rsplit("—", 1)[1].strip()
            if tail:
                return tail
        toks = nm.split()
        return toks[-1] if toks else p["id"]
    _ka, _kb = _cmp_key(a), _cmp_key(b)
    if _ka == _kb:
        _ka, _kb = a["id"], b["id"]
    _title = ("مقارنة %s و%s — الفروق | %s" % (_ka, _kb, C.BRAND)
              if compact_title else
              "مقارنة %s و%s — الفروق والمواصفات | %s" % (a["name"], b["name"], C.BRAND))
    doc = head(_title,
               "مقارنة %s و%s مواصفة بمواصفة: الفروق، المميزات والعيوب، ومين يناسبه كل واحد — بمصادر من صفحة المصنّع." % (a["name"], b["name"]),
               path, depth, ld) + header(depth, "compare.html", True) + body + footer(depth) + scripts(depth, ("share",))
    return path, doc
