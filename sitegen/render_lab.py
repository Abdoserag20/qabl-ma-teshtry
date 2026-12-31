# -*- coding: utf-8 -*-
"""مختبر قبل ما تشتري — interactive tools. Every tool shows its method, assumptions and limits,
and its result is shareable by link. All math runs in the browser; nothing is stored."""
from . import config as C
from .templates import e, ICONS, head, header, footer, scripts
from .render import crumbs, crumb_ld, ORG


def _shell(path, title, desc, body, ld=None, extra=("lab",)):
    depth = path.count("/")
    doc = head(title, desc, path, depth, (ld or []) + [dict(ORG, **{"@context": "https://schema.org"})]) + \
        header(depth, "lab.html", True) + body + footer(depth) + scripts(depth, extra)
    return path, doc


def lab_index():
    body = """<section class="section section--tight"><div class="wrap">
  <nav class="crumbs" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a> <span>/</span> <span>المختبر</span></nav>
  <span class="eyebrow">القسم ٤</span>
  <h1>مختبر قبل ما تشتري</h1>
  <p class="lede">حاسبات وقرارات تفاعلية تحوّل الأرقام اللي على علبة الجهاز لرقم في فاتورتك. كل أداة بتقولك طريقة حسابها وافتراضاتها وحدودها، والنتيجة تقدر تشاركها برابط.</p>
  <div class="sections-map">
    <a class="sec-card" href="lab/electricity.html"><span class="sec-card__n">٠١</span><h3>حاسبة استهلاك الكهرباء</h3><p>قدرة الجهاز × ساعات التشغيل = استهلاك شهري وسنوي، والتكلفة بسعر الكيلوواط من فاتورتك.</p></a>
    <div class="sec-card sec-card--soon"><span class="sec-card__n">٠٢</span><h3>حاسبة قدرة التكييف</h3><p>BTU المناسب للمساحة والظروف (شمس، عدد الأفراد، الارتفاع).</p><span class="soon">قيد الإنشاء</span></div>
    <div class="sec-card sec-card--soon"><span class="sec-card__n">٠٣</span><h3>تكلفة التشغيل طويلة المدى</h3><p>مقارنة جهازين على ٥ سنين: كهرباء + مياه + صيانة تقديرية.</p><span class="soon">قيد الإنشاء</span></div>
    <div class="sec-card sec-card--soon"><span class="sec-card__n">٠٤</span><h3>أي جهاز يناسبك؟</h3><p>أسئلة قصيرة عن استخدامك، والنتيجة فئة مواصفات تناسبك — مش ماركة.</p><span class="soon">قيد الإنشاء</span></div>
  </div>
  <p class="hint mt-4">كل الأدوات بتشتغل جوه المتصفح: مفيش بيانات بتتبعت لأي مكان، ومفيش كوكيز.</p>
</div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "مختبر قبل ما تشتري",
           "url": C.SITE_URL + "/lab.html", "inLanguage": "ar"}]
    return _shell("lab.html", "مختبر قبل ما تشتري — حاسبات وقرارات | %s" % C.BRAND,
                  "حاسبات تفاعلية لاستهلاك الكهرباء وقدرة التكييف وتكلفة التشغيل، بشرح طريقة الحساب والافتراضات والحدود.",
                  body, ld)


def electricity():
    body = """<section class="section section--tight"><div class="wrap">
  <nav class="crumbs" aria-label="مسار التنقل"><a href="../index.html">الرئيسية</a> <span>/</span> <a href="../lab.html">المختبر</a> <span>/</span> <span>حاسبة الكهرباء</span></nav>
  <span class="eyebrow">أداة ٠١</span>
  <h1>حاسبة استهلاك الكهرباء</h1>
  <p class="lede">اكتب قدرة الجهاز بالواط، وعدد ساعات استخدامه في اليوم، وعدد أيام الشهر. الحاسبة تطلعلك الاستهلاك الشهري والسنوي بالكيلوواط/ساعة، والتكلفة لو كتبت سعر الكيلوواط من فاتورتك.</p>
  <div class="calc" data-tool="electricity">
    <div class="calc-grid">
      <label class="field"><span>اسم الجهاز (اختياري)</span><input class="input" type="text" data-label placeholder="مثال: غسالة أطباق" maxlength="40"></label>
      <label class="field"><span>قدرة الجهاز (واط)</span><input class="input" type="number" inputmode="decimal" data-w min="1" max="20000" step="1" placeholder="مثال: 2000"></label>
      <label class="field"><span>ساعات التشغيل في اليوم</span><input class="input" type="number" inputmode="decimal" data-h min="0" max="24" step="0.5" placeholder="مثال: 1.5"></label>
      <label class="field"><span>أيام الاستخدام في الشهر</span><input class="input" type="number" inputmode="number" data-d min="1" max="31" step="1" placeholder="مثال: 30"></label>
      <label class="field"><span>سعر الكيلوواط/ساعة (جنيه) — من فاتورتك</span><input class="input" type="number" inputmode="decimal" data-price min="0" max="50" step="0.01" placeholder="اختياري"></label>
    </div>
    <div class="out" data-out></div>
    <div class="row mt-3" style="gap:10px;flex-wrap:wrap"><button class="btn btn--ghost btn--sm" type="button" data-share>شارك النتيجة برابط</button></div>
    <div class="form-msg" data-share-msg role="status" aria-live="polite"></div>
  </div>
  <div class="prose mt-4">
    <h2>طريقة الحساب</h2>
    <p>الاستهلاك اليومي (كيلوواط/ساعة) = القدرة بالواط ÷ ١٠٠٠ × ساعات التشغيل. الاستهلاك الشهري = اليومي × أيام الاستخدام. السنوي = الشهري × ١٢. التكلفة = الاستهلاك × سعر الكيلوواط اللي بتكتبه إنت.</p>
    <h2>الافتراضات والحدود</h2>
    <ul>
      <li>الحساب بيفترض إن الجهاز بيسحب قدرته الاسمية طول مدة التشغيل. في الواقع أجهزة كتير بتسحب أقل (مثلاً التكييف الإنفرتر، الغسالة في برامج قصيرة) أو أكتر (لحظة بدء التشغيل) — فالرقم تقديري.</li>
      <li>سعر الكيلوواط مختلف حسب الشريحة والاستهلاك الشهري للمنزل، وعشان كده إحنا مش بنفترضه: بتكتبه من فاتورتك.</li>
      <li>الحاسبة مش بتشمل رسوم الخدمة الثابتة ولا الضرائب.</li>
    </ul>
    <h2>الخصوصية</h2>
    <p>كل الحساب بيتم جوه متصفحك. مفيش أرقام بتتبعت لسيرفر، ومفيش كوكيز. لو شاركت الرابط، الأرقام اللي كتبتها بتكون في الرابط نفسه وبس.</p>
  </div>
</div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "حاسبة استهلاك الكهرباء",
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ar",
           "url": C.SITE_URL + "/lab/electricity.html", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}},
          crumb_ld([("../index.html", "الرئيسية"), ("../lab.html", "المختبر"), ("", "حاسبة الكهرباء")])]
    return _shell("lab/electricity.html", "حاسبة استهلاك الكهرباء والتكلفة | %s" % C.BRAND,
                  "احسب استهلاك أي جهاز منزلي بالكيلوواط/ساعة شهريًا وسنويًا، والتكلفة بسعر الكيلوواط من فاتورتك — بشرح طريقة الحساب والحدود.",
                  body, ld)
