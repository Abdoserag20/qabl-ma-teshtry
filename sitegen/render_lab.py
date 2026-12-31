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
    <a class="sec-card" href="lab/air-conditioner.html"><span class="sec-card__n">٠٢</span><h3>حاسبة قدرة التكييف</h3><p>BTU المناسب للمساحة والظروف (شمس، الدور، عدد الأفراد) بجدول جهاز حماية المستهلك.</p></a>
    <a class="sec-card" href="lab/running-cost.html"><span class="sec-card__n">٠٣</span><h3>تكلفة التشغيل طويلة المدى</h3><p>قارن جهازين على ٥ سنين: كهرباء بسعر فاتورتك + صيانة بتكتبها إنت.</p></a>
    <a class="sec-card" href="lab/unit-price.html"><span class="sec-card__n">٠٤</span><h3>حاسبة سعر الوحدة</h3><p>عبوة كبيرة ولا صغيرة؟ قارن سعر الكيلو أو اللتر أو القطعة بين اختيارين وتعرف الأوفر فعلًا.</p></a>
    <a class="sec-card" href="lab/washer-load.html"><span class="sec-card__n">٠٥</span><h3>أي حمولة غسالة تناسبك؟</h3><p>عدد أفراد البيت وعدد الغسلات في الأسبوع يحددوا الحمولة المناسبة — مش العكس.</p></a>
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


def air_conditioner():
    body = """<section class="section section--tight"><div class="wrap">
  <nav class="crumbs" aria-label="مسار التنقل"><a href="../index.html">الرئيسية</a> <span>/</span> <a href="../lab.html">المختبر</a> <span>/</span> <span>حاسبة التكييف</span></nav>
  <span class="eyebrow">أداة ٠٢</span>
  <h1>حاسبة قدرة التكييف</h1>
  <p class="lede">اكتب مساحة المكان وظروفه، والحاسبة تقولك نطاق BTU المناسب وأقرب سعة قياسية تشتريها. الحساب مبني على جدول تقريبي منشور من جهاز حماية المستهلك المصري، ومكتوب جنبه كل معامل استخدمناها وحدودها.</p>
  <div class="calc" data-tool="ac">
    <div class="calc-grid">
      <label class="field"><span>مساحة المكان (متر مربع)</span><input class="input" type="number" inputmode="decimal" data-area min="4" max="200" step="0.5" placeholder="مثال: 20"></label>
      <label class="field"><span>ارتفاع السقف (متر)</span><input class="input" type="number" inputmode="decimal" data-height min="2" max="5" step="0.1" value="2.7"></label>
      <label class="field"><span>التعرض للشمس</span>
        <select class="input" data-sun>
          <option value="0">ظل معظم اليوم</option>
          <option value="1" selected>شمس جزء من اليوم</option>
          <option value="2">شمس مباشرة معظم اليوم</option>
        </select></label>
      <label class="field"><span>الدور</span>
        <select class="input" data-floor>
          <option value="0">دور أرضي أو متوسط</option>
          <option value="1">آخر دور تحت السطح مباشرة</option>
        </select></label>
      <label class="field"><span>عدد الأفراد عادةً</span><input class="input" type="number" inputmode="number" data-people min="1" max="20" step="1" value="2"></label>
      <label class="field"><span>نوع المكان</span>
        <select class="input" data-room>
          <option value="0">غرفة نوم</option>
          <option value="0.05" selected>صالة / معيشة</option>
          <option value="0.10">مطبخ</option>
        </select></label>
    </div>
    <div class="out" data-out></div>
    <div class="row mt-3" style="gap:10px;flex-wrap:wrap"><button class="btn btn--ghost btn--sm" type="button" data-share>شارك النتيجة برابط</button></div>
    <div class="form-msg" data-share-msg role="status" aria-live="polite"></div>
  </div>
  <div class="prose mt-4">
    <h2>طريقة الحساب</h2>
    <p>الأساس هو الجدول التقريبي المنشور من جهاز حماية المستهلك المصري، واللي بيربط المساحة بالقدرة: ١٠ متر مربع ≈ ١٠ آلاف BTU (١.٢٥ حصان)، ١٢ متر ≈ ١٢ ألف BTU (١.٥ حصان)، ١٦ متر ≈ ١٦ ألف BTU (٢ حصان)، ٢٠ متر ≈ ٢٠ ألف BTU (٢.٥ حصان)، ٢٢–٢٤ متر ≈ ٢٤ ألف BTU (٣ حصان)، ٣٠–٣٢ متر ≈ ٣٢ ألف BTU (٤ حصان)، ٣٦–٤٠ متر ≈ ٤٠ ألف BTU (٥ حصان)، ٤٥–٤٨ متر ≈ ٤٨ ألف BTU (٦ حصان).</p>
    <p>الحاسبة تحوّل الجدول لمعامل: <b>١٠٠٠ BTU لكل متر مربع</b> كأساس، وبعدها تضيف معاملات للظروف اللي الجهاز الرسمي نفسه بيذكر إنها بتأثر على الحمل الحراري: التعرض للشمس، الدور تحت السطح، عدد الأفراد، نوع المكان، وارتفاع السقف.</p>
    <h2>الافتراضات والحدود</h2>
    <ul>
      <li>المعاملات اللي بتتضاف بعد الأساس (شمس، دور، أفراد، مطبخ، ارتفاع سقف) <b>تقديرات عملية من عندنا</b> وليست من الجدول الرسمي، وهدفها تعطيك نطاق أوسع مش رقم قاطع.</li>
      <li>جهاز حماية المستهلك نفسه بيقول إن حساب المساحة هو «أقل الحسابات دقة»، وإن الحساب الصحيح بيحتاج حساب أحمال حرارية (نوع الحوائط، العزل، الزجاج، الأجهزة).</li>
      <li>الحاسبة مش بتعرف درجة الحرارة اللي إنت عايزها ولا جودة العزل ولا عدد النوافذ — وكلها بتأثر.</li>
      <li>قبل الشراء والتركيب، اسأل فني تكييف معتمد يقيس المكان فعلًا. الرقم هنا للاسترشاد وللمقارنة بين الأجهزة، مش بديل عن قياس.</li>
    </ul>
    <h2>المصادر</h2>
    <p>جهاز حماية المستهلك المصري — «الجهد المطلوب للمساحات بالنسبة لأجهزة التكيف» (تاريخ الزيارة: ٣١ ديسمبر ٢٠٢٦).</p>
    <h2>الخصوصية</h2>
    <p>الحساب كله جوه متصفحك، مفيش بيانات بتتبعت لأي مكان.</p>
  </div>
</div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "حاسبة قدرة التكييف",
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ar",
           "url": C.SITE_URL + "/lab/air-conditioner.html", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}},
          crumb_ld([("../index.html", "الرئيسية"), ("../lab.html", "المختبر"), ("", "حاسبة التكييف")])]
    return _shell("lab/air-conditioner.html", "حاسبة قدرة التكييف (BTU) حسب المساحة | %s" % C.BRAND,
                  "احسب قدرة التكييف المناسبة لمساحة المكان وظروفه: نطاق BTU وأقرب سعة قياسية، بجدول جهاز حماية المستهلك المصري والحدود مكتوبة.",
                  body, ld)


def running_cost():
    body = """<section class="section section--tight"><div class="wrap">
  <nav class="crumbs" aria-label="مسار التنقل"><a href="../index.html">الرئيسية</a> <span>/</span> <a href="../lab.html">المختبر</a> <span>/</span> <span>تكلفة التشغيل</span></nav>
  <span class="eyebrow">أداة ٠٣</span>
  <h1>تكلفة التشغيل طويلة المدى</h1>
  <p class="lede">قارن جهازين على مدى سنين: الكهرباء + الصيانة اللي بتكتبها إنت. كل الأرقام من عندك — إحنا مش بنفترض سعر كيلوواط ولا تكلفة صيانة، لأنها بتختلف من بيت لبيت ومن شريحة لشريحة.</p>
  <div class="calc" data-tool="running">
    <div class="calc-grid">
      <label class="field"><span>سعر الكيلوواط/ساعة (جنيه)</span><input class="input" type="number" inputmode="decimal" data-price min="0" max="50" step="0.01" placeholder="من فاتورتك"></label>
      <label class="field"><span>عدد أيام الاستخدام في الشهر</span><input class="input" type="number" inputmode="number" data-days min="1" max="31" step="1" value="30"></label>
      <label class="field"><span>عدد سنين المقارنة</span><input class="input" type="number" inputmode="number" data-years min="1" max="15" step="1" value="5"></label>
    </div>
    <div class="calc-grid">
      <label class="field"><span>الجهاز الأول — اسم</span><input class="input" type="text" data-a-name placeholder="مثال: غسالة أ" maxlength="30"></label>
      <label class="field"><span>قدرته (واط)</span><input class="input" type="number" inputmode="decimal" data-a-w min="1" max="20000" step="1" placeholder="مثال: 2000"></label>
      <label class="field"><span>ساعات استخدامه في اليوم</span><input class="input" type="number" inputmode="decimal" data-a-h min="0" max="24" step="0.5" placeholder="مثال: 1.5"></label>
      <label class="field"><span>صيانة سنوية تقديرية (جنيه)</span><input class="input" type="number" inputmode="decimal" data-a-m min="0" max="100000" step="50" placeholder="اختياري"></label>
    </div>
    <div class="calc-grid">
      <label class="field"><span>الجهاز التاني — اسم</span><input class="input" type="text" data-b-name placeholder="مثال: غسالة ب" maxlength="30"></label>
      <label class="field"><span>قدرته (واط)</span><input class="input" type="number" inputmode="decimal" data-b-w min="1" max="20000" step="1" placeholder="مثال: 1800"></label>
      <label class="field"><span>ساعات استخدامه في اليوم</span><input class="input" type="number" inputmode="decimal" data-b-h min="0" max="24" step="0.5" placeholder="مثال: 1.5"></label>
      <label class="field"><span>صيانة سنوية تقديرية (جنيه)</span><input class="input" type="number" inputmode="decimal" data-b-m min="0" max="100000" step="50" placeholder="اختياري"></label>
    </div>
    <div class="out" data-out></div>
    <div class="row mt-3" style="gap:10px;flex-wrap:wrap"><button class="btn btn--ghost btn--sm" type="button" data-share>شارك النتيجة برابط</button></div>
    <div class="form-msg" data-share-msg role="status" aria-live="polite"></div>
  </div>
  <div class="prose mt-4">
    <h2>طريقة الحساب</h2>
    <p>الاستهلاك الشهري (ك.و.س) = القدرة ÷ ١٠٠٠ × ساعات التشغيل × أيام الاستخدام. الاستهلاك السنوي = الشهري × ١٢. تكلفة الكهرباء = الاستهلاك × سعر الكيلوواط. التكلفة الكلية = (كهرباء × عدد السنين) + (صيانة سنوية × عدد السنين).</p>
    <h2>الافتراضات والحدود</h2>
    <ul>
      <li>سعر الكيلوواط وصيانة كل جهاز <b>من عندك</b> — الحاسبة مش بتفترض أي سعر.</li>
      <li>الحساب بيفترض إن القدرة المكتوبة هي اللي بتتسحب طول مدة التشغيل. في الواقع أجهزة كتير بتسحب أقل أو أعلى حسب البرنامج وطريقة الاستخدام.</li>
      <li>مش بنحسب سعر شراء الجهاز نفسه، ولا تغيّر سعر الكهرباء في المستقبل، ولا الأعطال الكبيرة خارج الصيانة السنوية.</li>
      <li>الأرقام للمقارنة بين جهازين، مش للتنبؤ بفاتورتك بالجنيه بالظبط.</li>
    </ul>
    <h2>الخصوصية</h2>
    <p>الحساب كله جوه متصفحك. لو شاركت الرابط، الأرقام بتكون في الرابط نفسه بس.</p>
  </div>
</div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "حاسبة تكلفة التشغيل طويلة المدى",
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ar",
           "url": C.SITE_URL + "/lab/running-cost.html", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}},
          crumb_ld([("../index.html", "الرئيسية"), ("../lab.html", "المختبر"), ("", "تكلفة التشغيل")])]
    return _shell("lab/running-cost.html", "حاسبة تكلفة التشغيل طويلة المدى (كهرباء + صيانة) | %s" % C.BRAND,
                  "قارن تكلفة تشغيل جهازين على ٥ سنين: كهرباء بسعر فاتورتك + صيانة بتكتبها إنت — بدون أسعار مفترضة.",
                  body, ld)

def unit_price():
    body = """<section class="section section--tight"><div class="wrap">
  <nav class="crumbs" aria-label="مسار التنقل"><a href="../index.html">الرئيسية</a> <span>/</span> <a href="../lab.html">المختبر</a> <span>/</span> <span>سعر الوحدة</span></nav>
  <span class="eyebrow">أداة ٠٤</span>
  <h1>حاسبة سعر الوحدة</h1>
  <p class="lede">عبوة كبيرة بسعر أعلى مش معناها إنها أغلى. اكتب السعر والكمية للاختيارين، والحاسبة تطلعلك سعر الكيلو أو اللتر أو القطعة، وتقولك الأوفر بنسبة كام.</p>
  <div class="calc" data-tool="unit">
    <div class="calc-grid">
      <label class="field"><span>وحدة القياس</span><select class="input" data-unit><option value="كجم">كجم</option><option value="لتر">لتر</option><option value="قطعة">قطعة</option><option value="غسلة">غسلة</option><option value="متر">متر</option><option value="١٠٠ جرام">١٠٠ جرام</option></select></label>
    </div>
    <div class="calc-grid">
      <label class="field"><span>الاختيار الأول — اسم (اختياري)</span><input class="input" type="text" data-a-name placeholder="مثال: عبوة ٥ كيلو" maxlength="30"></label>
      <label class="field"><span>السعر (جنيه)</span><input class="input" type="number" inputmode="decimal" data-a-price min="0" step="0.01" placeholder="مثال: 120"></label>
      <label class="field"><span>الكمية (بالوحدة)</span><input class="input" type="number" inputmode="decimal" data-a-qty min="0" step="0.01" placeholder="مثال: 5"></label>
    </div>
    <div class="calc-grid">
      <label class="field"><span>الاختيار التاني — اسم (اختياري)</span><input class="input" type="text" data-b-name placeholder="مثال: عبوة ١ كيلو" maxlength="30"></label>
      <label class="field"><span>السعر (جنيه)</span><input class="input" type="number" inputmode="decimal" data-b-price min="0" step="0.01" placeholder="مثال: 30"></label>
      <label class="field"><span>الكمية (بالوحدة)</span><input class="input" type="number" inputmode="decimal" data-b-qty min="0" step="0.01" placeholder="مثال: 1"></label>
    </div>
    <div class="out" data-out></div>
    <div class="row mt-3" style="gap:10px;flex-wrap:wrap"><button class="btn btn--ghost btn--sm" type="button" data-share>شارك النتيجة برابط</button></div>
    <div class="form-msg" data-share-msg role="status" aria-live="polite"></div>
  </div>
  <div class="prose mt-4">
    <h2>طريقة الحساب</h2>
    <p>سعر الوحدة = السعر ÷ الكمية. الاختيار الأوفر هو اللي سعر وحدته أقل. نسبة الفرق = (الأغلى − الأوفر) ÷ الأغلى × ١٠٠، يعني كام في المية بتوفر لو اخترت الأوفر.</p>
    <h2>الافتراضات والحدود</h2>
    <ul>
      <li>الحساب بيفترض إن الاختيارين <b>نفس المنتج أو نفس الجودة</b> ونفس الوحدة. مقارنة كيلو أرز بكيلو أرز مفيدة؛ كيلو أرز بكيلو مكرونة مش مقارنة.</li>
      <li>راجع الوزن الصافي (net) مش الوزن بالقشرة أو بالعبوة، خصوصًا في المنظفات والمواد السائلة.</li>
      <li>الحاسبة مش بتحسب الشحن ولا التوصيل ولا العروض المرتبطة بحد أدنى للشراء. لو في شحن، ضيفه على السعر قبل ما تكتبه.</li>
      <li>الكمية الكبيرة بتوفر في سعر الوحدة، بس بتكلف فلوس أكتر مرة واحدة وممكن تبوظ قبل ما تخلص — وازن بين الاتنين.</li>
    </ul>
    <h2>الخصوصية</h2>
    <p>الحساب كله جوه متصفحك. لو شاركت الرابط، الأرقام بتكون في الرابط نفسه بس.</p>
  </div>
</div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "حاسبة سعر الوحدة",
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ar",
           "url": C.SITE_URL + "/lab/unit-price.html", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}},
          crumb_ld([("../index.html", "الرئيسية"), ("../lab.html", "المختبر"), ("", "سعر الوحدة")])]
    return _shell("lab/unit-price.html", "حاسبة سعر الوحدة — عبوة كبيرة ولا صغيرة؟ | %s" % C.BRAND,
                  "قارن سعر الكيلو أو اللتر أو القطعة بين اختيارين وتعرف الأوفر ونسبة الفرق — حساب جوه المتصفح بدون أسعار مفترضة.",
                  body, ld)

def washer_load():
    body = """<section class="section section--tight"><div class="wrap">
  <nav class="crumbs" aria-label="مسار التنقل"><a href="../index.html">الرئيسية</a> <span>/</span> <a href="../lab.html">المختبر</a> <span>/</span> <span>حمولة الغسالة</span></nav>
  <span class="eyebrow">أداة ٠٥</span>
  <h1>أي حمولة غسالة تناسبك؟</h1>
  <p class="lede">الحمولة مش «أكبر أحسن». اكتب عدد أفراد البيت وعدد الغسلات في الأسبوع، والأداة تقولك الفئة المناسبة (٧–٨ / ٩–١٠ / ١١–١٣ كجم) وليه — وتوديك على الدليل اللي يشرح الفئة دي.</p>
  <div class="calc" data-tool="load">
    <div class="calc-grid">
      <label class="field"><span>عدد أفراد البيت</span><input class="input" type="number" inputmode="number" data-people min="1" max="12" step="1" placeholder="مثال: 4"></label>
      <label class="field"><span>عدد الغسلات في الأسبوع</span><input class="input" type="number" inputmode="number" data-washes min="1" max="14" step="1" placeholder="مثال: 3"></label>
      <label class="field"><span>فيه مفارش/بطانيات كبيرة بتغسلها في البيت؟</span><select class="input" data-bulky><option value="0">لأ</option><option value="1">أيوه</option></select></label>
    </div>
    <div class="out" data-out></div>
    <div class="row mt-3" style="gap:10px;flex-wrap:wrap"><button class="btn btn--ghost btn--sm" type="button" data-share>شارك النتيجة برابط</button></div>
    <div class="form-msg" data-share-msg role="status" aria-live="polite"></div>
  </div>
  <div class="prose mt-4">
    <h2>طريقة القرار</h2>
    <p>الفكرة إن الحمولة بتتحسب بعدد الدورات في الأسبوع مش بعدد الأفراد لوحده: بيت من ٦ أفراد بيغسل مرتين في الأسبوع ممكن يكون أنسب ليه حمولة أصغر من بيت من ٤ بيغسل كل يوم. القواعد اللي بتستخدمها الأداة:</p>
    <ul>
      <li><b>١١–١٣ كجم:</b> فيه مفارش/بطانيات كبيرة، أو ٦ أفراد أو أكتر، أو ٥ غسلات أو أكتر في الأسبوع.</li>
      <li><b>٩–١٠ كجم:</b> ٤–٥ أفراد، أو ٣–٤ غسلات في الأسبوع.</li>
      <li><b>٧–٨ كجم:</b> أقل من ٤ أفراد وأقل من ٣ غسلات في الأسبوع.</li>
    </ul>
    <h2>الافتراضات والحدود</h2>
    <ul>
      <li>دي <b>قاعدة إرشادية</b> مش قاعدة من مصنّع. جدول التغطية بيختلف من موديل للتاني، فراجع صفحة المصنّع للموديل اللي بتشتريه.</li>
      <li>الحمولة الأكبر مش معناها تنظيف أحسن: دورة بحمولة قليلة في حلة كبيرة بتقلل كفاءة الغسيل.</li>
      <li>قيس مكان الغسالة ومسار الدخول قبل الشراء — الحمولة الأكبر جسم أعرض وأثقل.</li>
      <li>الأداة مش بتقول ماركة ولا موديل، ومش بتفترض أسعار.</li>
    </ul>
    <h2>الخصوصية</h2>
    <p>الحساب كله جوه متصفحك. لو شاركت الرابط، الأرقام بتكون في الرابط نفسه بس.</p>
  </div>
</div></section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "أي حمولة غسالة تناسبك؟",
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ar",
           "url": C.SITE_URL + "/lab/washer-load.html", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}},
          crumb_ld([("../index.html", "الرئيسية"), ("../lab.html", "المختبر"), ("", "حمولة الغسالة")])]
    return _shell("lab/washer-load.html", "أي حمولة غسالة تناسبك؟ حاسبة القرار | %s" % C.BRAND,
                  "أداة تحدد فئة حمولة الغسالة المناسبة (٧–٨ / ٩–١٠ / ١١–١٣ كجم) على أساس عدد أفراد البيت وعدد الغسلات في الأسبوع — بدون ماركات ولا أسعار.",
                  body, ld)
