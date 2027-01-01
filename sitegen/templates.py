# -*- coding: utf-8 -*-
"""HTML templates and components."""
import html, json, os
from . import config as C

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def gsc_meta():
    try:
        tok = open(os.path.join(_ROOT, "gsc_verification.txt"), encoding="utf-8").read().strip()
    except Exception:
        tok = ""
    return ('<meta name="google-site-verification" content="%s">' % tok) if tok else ""

def e(s):
    return html.escape(str(s or ""), quote=True)

ICONS = {
"search":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
"sun":'<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.4 5.4l1.6 1.6M17 17l1.6 1.6M18.6 5.4 17 7M7 17l-1.6 1.6"/></svg>',
"moon":'<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 14.3A8.6 8.6 0 0 1 9.7 3.5a8.7 8.7 0 1 0 10.8 10.8Z"/></svg>',
"menu":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
"heart":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 20s-7-4.4-7-9a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 4.6-7 9-7 9Z"/></svg>',
"compare":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h16M4 12h10M4 17h6"/></svg>',
"arrow":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>',
"check":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>',
"clock":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>',
"user":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="8.5" r="3.6"/><path d="M4.8 20c1.2-3.4 4-5.1 7.2-5.1s6 1.7 7.2 5.1"/></svg>',
"external":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4l-8.5 8.5"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
"washer":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="4" y="3.5" width="16" height="17" rx="3"/><circle cx="12" cy="14" r="4"/><path d="M7 7.5h.01M10 7.5h.01"/></svg>',
"microwave":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><rect x="5" y="8" width="10" height="8" rx="1.5"/><path d="M18 9v.01M18 12v.01M18 15v.01"/></svg>',
"fridge":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="6" y="2.5" width="12" height="19" rx="3"/><path d="M6 10h12M9 6v2M9 13v2"/></svg>',
"ac":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><rect x="3" y="5" width="18" height="7" rx="2.5"/><path d="M7 15.5c0 1.6 1.3 1.6 1.3 3M12 15.5c0 1.6 1.3 1.6 1.3 3M17 15.5c0 1.6 1.3 1.6 1.3 3"/></svg>',
"cooker":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8" cy="9" r="1.6"/><circle cx="16" cy="9" r="1.6"/><path d="M3 14h18"/></svg>',
"kitchen":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="6" width="18" height="12" rx="2.5"/><rect x="6.5" y="9" width="7" height="6" rx="1.4"/><path d="M17 9v6"/></svg>',
"coffee":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 8h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V8Z"/><path d="M17 9h1.8a2.2 2.2 0 0 1 0 4.4H17"/><path d="M4 21h13"/></svg>',
"heater":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M12 3.5c3 3.2 5.5 5.7 5.5 9a5.5 5.5 0 0 1-11 0c0-3.3 2.5-5.8 5.5-9Z"/></svg>',
"vacuum":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="6" cy="17.5" r="3.2"/><path d="M6 14.3V8a3 3 0 0 1 3-3h6"/><rect x="14" y="3" width="6.5" height="6" rx="2"/><path d="M9.2 17.5H19"/></svg>',
"fan":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="2"/><path d="M12 10c0-3 .6-5.5 3-5.5S18 7 15.5 8.6M14 12c3 0 5.5.6 5.5 3S17 18 15.4 15.5M10 14c0 3-.6 5.5-3 5.5S6 17 8.5 15.4"/></svg>',
"shield":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M12 3l7.5 3.4v6.2c0 4.2-3.2 7.2-7.5 8.9-4.3-1.7-7.5-4.7-7.5-8.9V6.4L12 3Z"/><path d="M9 12.2l2.2 2.2 4-4.3"/></svg>',
"mail":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/></svg>',
"logout":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M15 5h3a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-3"/><path d="M10 8l-4 4 4 4M6 12h9"/></svg>',
"filter":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 6h16M7 12h10M10 18h4"/></svg>',
}

def theme_boot():
    return ('<script>(function(){var d=document.documentElement;d.className+=" js";try{'
            'var q=(location.search.match(/[?&]theme=(dark|light)/)||[])[1];'
            'var t=q||localStorage.getItem("qmt-theme")||'
            '(window.matchMedia("(prefers-color-scheme: light)").matches?"light":"dark");'
            'd.setAttribute("data-theme",t);}catch(e){}})();</script>')




def _asset_ver(path):
    """Short content hash so a deploy never leaves users on a cached old stylesheet or script."""
    import hashlib, os
    try:
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", path), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:8]
    except Exception:
        return "1"


def page_title(title):
    """Keep SERP titles inside ~62 characters: drop the brand suffix before truncating meaning."""
    title = (title or "").strip()
    suffix = " | " + C.BRAND
    if len(title) <= 62:
        return title
    bare = title[:-len(suffix)].strip() if title.endswith(suffix) else title
    if len(bare) > 62:
        cut = bare[:62]
        if " " in cut:
            cut = cut[:cut.rfind(" ")]
        bare = cut.rstrip(" —-،,") + "…"
    return bare


def csp():
    """Content-Security-Policy delivered as a meta tag (GitHub Pages cannot set headers).
    Only our own origin, our own fonts, and the Supabase API may be used."""
    g = (" https://www.googletagmanager.com https://www.google-analytics.com"
         " https://pagead2.googlesyndication.com https://partner.googleadservices.com"
         " https://googleads.g.doubleclick.net https://tpc.googlesyndication.com"
         " https://*.googlesyndication.com https://securepubads.g.doubleclick.net"
         " https://*.doubleclick.net https://adservice.google.com"
         " https://fundingchoicesmessages.google.com https://*.adtrafficquality.google")
    return ("default-src 'self'; base-uri 'self'; object-src 'none'; "
            "img-src 'self' data:" + g + "; font-src 'self'; style-src 'self' 'unsafe-inline'; "
            "script-src 'self' 'unsafe-inline'" + g + "; "
            "connect-src 'self' " + C.SUPABASE_URL.rstrip("/") + g + "; "
            "frame-src https://googleads.g.doubleclick.net https://tpc.googlesyndication.com"
            " https://*.googlesyndication.com https://securepubads.g.doubleclick.net"
            " https://*.doubleclick.net https://fundingchoicesmessages.google.com"
            " https://*.adtrafficquality.google"
            " https://www.google.com; "
            "form-action 'self'; upgrade-insecure-requests")


def head(title, desc, url, depth, jsonld=None, og_type="website", extra_head="", image=None, noindex=False):
    root = "../" * depth
    _u = (url or "").lstrip("/")
    abs_url = (C.SITE_URL.rstrip("/") + "/") if _u in ("", "index.html") else (C.SITE_URL.rstrip("/") + "/" + _u)
    og_image = C.SITE_URL.rstrip("/") + "/" + (image or "assets/img/og.png")
    ld = ""
    for d in (jsonld or []):
        ld += '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "</script>\n"
    robots = '<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'
    parts = []
    parts.append('<!doctype html>\n<html lang="ar" dir="rtl" data-theme="dark" data-base="%s">\n<head>' % root)
    parts.append('<meta charset="utf-8">')
    parts.append('<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">')
    parts.append('<title>%s</title>' % e(page_title(title)))
    parts.append('<meta name="description" content="%s">' % e(desc))
    parts.append('<link rel="canonical" href="%s">' % abs_url)
    parts.append(robots)
    parts.append('<meta name="theme-color" content="#040A24">')
    if getattr(C, "ADSENSE_CLIENT", ""):
        parts.append('<meta name="google-adsense-account" content="%s">' % C.ADSENSE_CLIENT)
        parts.append('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=%s" crossorigin="anonymous"></script>' % C.ADSENSE_CLIENT)
    parts.append('<meta name="referrer" content="strict-origin-when-cross-origin">')
    parts.append('<meta http-equiv="Content-Security-Policy" content="%s">' % csp())
    parts.append('<meta property="og:type" content="%s">' % og_type)
    parts.append('<meta property="og:site_name" content="%s">' % e(C.BRAND))
    parts.append('<meta property="og:locale" content="%s">' % C.LOCALE)
    parts.append('<meta property="og:title" content="%s">' % e(title))
    parts.append('<meta property="og:description" content="%s">' % e(desc))
    parts.append('<meta property="og:url" content="%s">' % abs_url)
    parts.append('<meta property="og:image" content="%s">' % og_image)
    parts.append('<meta property="og:image:width" content="1200">')
    parts.append('<meta property="og:image:height" content="630">')
    parts.append('<meta name="twitter:card" content="summary_large_image">')
    parts.append('<meta name="twitter:title" content="%s">' % e(title))
    parts.append('<meta name="twitter:description" content="%s">' % e(desc))
    parts.append('<meta name="twitter:image" content="%s">' % og_image)
    parts.append(gsc_meta())
    parts.append('<link rel="icon" href="%sassets/brand/favicon/favicon.ico" sizes="any">' % root)
    parts.append('<link rel="icon" type="image/png" sizes="32x32" href="%sassets/brand/favicon/favicon-32.png">' % root)
    parts.append('<link rel="icon" type="image/png" sizes="16x16" href="%sassets/brand/favicon/favicon-16.png">' % root)
    parts.append('<link rel="apple-touch-icon" sizes="180x180" href="%sassets/brand/favicon/apple-touch-icon-180.png">' % root)
    parts.append('<link rel="preload" href="%sassets/fonts/plex-arabic-400.woff2" as="font" type="font/woff2" crossorigin>' % root)
    parts.append('<link rel="stylesheet" href="%sassets/css/site.css?v=%s">' % (root, _asset_ver("css/site.css")))
    if C.ACCOUNTS_ENABLED:
        import json as _json
        parts.append('<script>window.QMT_SUPABASE=%s;</script>' % _json.dumps(
            {"url": C.SUPABASE_URL, "anonKey": C.SUPABASE_ANON_KEY}, ensure_ascii=False))
    if C.GA4_ID:
        parts.append('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>' % C.GA4_ID)
        parts.append("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','%s',{anonymize_ip:true});</script>" % C.GA4_ID)
    parts.append(theme_boot())
    parts.append(extra_head)
    parts.append(ld + "</head>\n<body>")
    return "\n".join(parts)

def header(depth, active="", account=False):
    root = "../" * depth
    nav = []
    for href, label in C.NAV:
        cur = ' aria-current="page"' if href == active else ""
        nav.append('<a href="%s%s"%s>%s</a>' % (root, href, cur, e(label)))
    drawer_links = "".join(nav)
    user_block = ('<a class="icon-btn" href="%saccount.html" aria-label="حسابي" title="حسابي">%s</a>' % (root, ICONS["user"])) if C.ACCOUNTS_ENABLED else ""
    search_form = (
      '<form class="search search--header" role="search" data-search action="%ssearch.html">' % root +
      '<span class="search-icon" aria-hidden="true">%s</span>' % ICONS["search"] +
      '<input type="search" name="q" placeholder="دوّر على جهاز أو دليل…" aria-label="ابحث في الموقع" autocomplete="off">' +
      '<button class="btn btn--sm" type="submit">ابحث</button>' +
      '<div class="search-results" data-search-results role="listbox" aria-label="نتائج البحث"></div></form>')
    return f"""<a class="skip" href="#main">تخطَّ إلى المحتوى</a>
<div class="bg-fx" aria-hidden="true"></div>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{root}index.html" aria-label="{e(C.BRAND)} — الرئيسية">
      <img class="brand-logo brand-logo--dark" src="{root}assets/brand/svg/qabl-logo-horizontal-dark.svg" alt="قبل ما تشتري" width="173" height="44" fetchpriority="high">
      <img class="brand-logo brand-logo--light" src="{root}assets/brand/svg/qabl-logo-horizontal-light.svg" alt="" width="173" height="44" aria-hidden="true">
    </a>
    <nav class="nav" aria-label="التنقل الرئيسي">{''.join(nav)}</nav>
    <div class="header-tools">
      {search_form}
      <div class="clock" title="التوقيت المحلي في مصر">
        <span class="dot" aria-hidden="true"></span>
        <time data-clock-time>--:--</time>
        <span class="clock-date" data-clock-date></span>
      </div>
      <button class="icon-btn theme-toggle" type="button" data-theme-toggle aria-pressed="false" aria-label="تبديل الوضع الليلي">%s%s</button>
      {user_block}
      <button class="icon-btn nav-toggle" type="button" data-drawer-toggle aria-expanded="false" aria-label="القائمة">%s</button>
    </div>
  </div>
  <div class="nav-drawer" data-drawer>{drawer_links}<a href="{root}search.html">بحث</a></div>
</header>
<main id="main">""" % (ICONS["sun"], ICONS["moon"], ICONS["menu"])

def search_block(depth, placeholder="ابحث عن جهاز، ماركة، أو مشكلة قبل ما تشتري…"):
    root = "../" * depth
    return f"""<form class="search" role="search" data-search action="{root}search.html">
  <span class="search-icon" aria-hidden="true">{ICONS['search']}</span>
  <input type="search" name="q" placeholder="{e(placeholder)}" aria-label="ابحث في الموقع" autocomplete="off">
  <button class="btn" type="submit">ابحث</button>
  <div class="search-results" data-search-results role="listbox" aria-label="نتائج البحث"></div>
</form>"""

def footer(depth):
    root = "../" * depth
    cols = ""
    for title, links in C.FOOTER_COLS:
        items = "".join('<li><a href="%s%s">%s</a></li>' % (root, h, e(l)) for h, l in links)
        cols += '<div><h4>%s</h4><ul>%s</ul></div>' % (e(title), items)
    legal = " · ".join('<a href="%s%s">%s</a>' % (root, h, e(l)) for h, l in C.LEGAL_LINKS)
    year = 2026
    return f"""</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="{root}index.html" aria-label="{e(C.BRAND)} — الرئيسية"><img class="brand-logo brand-logo--dark" src="{root}assets/brand/svg/qabl-logo-horizontal-dark.svg" alt="قبل ما تشتري" width="204" height="52" loading="lazy"><img class="brand-logo brand-logo--light" src="{root}assets/brand/svg/qabl-logo-horizontal-light.svg" alt="" width="204" height="52" aria-hidden="true" loading="lazy"></a>
        <p>{e(C.TAGLINE)}. محتوى مستقل مبني على المواصفات المنشورة من المصنّعين وتجارب المشترين — بدون أسعار مختلقة وبدون ادعاء تجربة يدوية.</p>
        <div class="clock mt-2" title="التوقيت المحلي في مصر"><span class="dot" aria-hidden="true"></span><time data-clock-time>--:--</time><span class="clock-date" data-clock-date></span></div>
      </div>
      {cols}
    </div>
    <p class="footer-note">بعض روابط المتاجر في الموقع قد تكون روابط تسويق بالعمولة؛ لو اشتريت من خلالها ممكن نكسب عمولة بدون أي زيادة في السعر عليك. التفضيلات والتقييمات مستقلة، والتفاصيل في <a href="{root}pages/disclosure.html">إفصاح التسويق بالعمولة</a>. الأسعار والتوفر بيتغيروا كل يوم، فالسعر النهائي دايمًا على صفحة المتجر.</p>
    <div class="footer-bottom">
      <span>© {year} {e(C.BRAND)} — كل الحقوق محفوظة</span>
      <span>{legal}</span>
    </div>
  </div>
</footer>
<div class="toasts" data-toasts></div>
<script src="{root}assets/js/app.js" defer></script>"""

def scripts(depth, names=()):
    """Every page gets the header search wiring, so the search box in the header works site-wide."""
    root = "../" * depth
    names = list(names)
    if "search" not in names:
        names = ["search"] + names
    if C.ACCOUNTS_ENABLED and "analytics" not in names:
        names = names + ["analytics"]
    out = "".join('<script src="%sassets/js/%s.js?v=%s" defer></script>' % (root, n, _asset_ver("js/%s.js" % n)) for n in names)
    return out + "\n</body>\n</html>\n"
