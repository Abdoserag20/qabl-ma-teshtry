# -*- coding: utf-8 -*-
"""Account pages: signup, login, forgot/reset password, confirmation, account, admin shell."""
from . import config as C
from .templates import e, head, header, footer, scripts

def _cfg_script():
    import json
    return ('<script>window.QMT_SUPABASE=%s;</script>' %
            json.dumps({"url": C.SUPABASE_URL, "anonKey": C.SUPABASE_ANON_KEY}, ensure_ascii=False))

def _shell(path, title, desc, body, extra_scripts=("auth",), noindex=True):
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": C.SITE_URL + "/" + path,
           "inLanguage": "ar"}]
    return path, head("%s | %s" % (title, C.BRAND), desc, path, 0, ld, noindex=noindex) + \
        header(0, "", True) + body + footer(0) + scripts(0, extra_scripts)

def _warn():
    return ('<div class="box warn hidden" data-auth-warning><h3>نظام الحسابات لسه بيتفعّل</h3>'
            '<p>الصفحة دي جاهزة لكن خدمة الحسابات مش متوصلة بالكامل بعد. المحتوى كله شغال من غير حساب.</p></div>')

def signup():
    body = f"""<div class="wrap"><div class="auth-card">
  <h1>إنشاء حساب</h1>
  <p class="lede">حساب واحد يحفظ مفضلتك ومقارناتك على كل أجهزتك. المحتوى متاح بدون حساب أصلًا.</p>
  {_warn()}
  <form data-form="signup" novalidate>
    <div class="field"><label for="su-name">الاسم</label>
      <input class="input" id="su-name" type="text" autocomplete="name" required maxlength="80" placeholder="اسمك"></div>
    <div class="field"><label for="su-email">البريد الإلكتروني</label>
      <input class="input" id="su-email" type="email" autocomplete="email" required maxlength="120" placeholder="name@example.com">
      <div class="hint">الحساب بيتفعّل فورًا بعد التسجيل. اكتب بريد حقيقي عشان تقدر تستعيد كلمة السر بعدين.</div></div>
    <div class="field"><label for="su-password">كلمة السر</label>
      <input class="input" id="su-password" type="password" autocomplete="new-password" required minlength="8" maxlength="72">
      <div class="pw-strength" data-pw-strength data-score="0"><i></i></div>
      <div class="hint">٨ حروف على الأقل — الأفضل ١٢ وفيهم رقم ورمز.</div></div>
    <div class="field"><label for="su-password2">تأكيد كلمة السر</label>
      <input class="input" id="su-password2" type="password" autocomplete="new-password" required minlength="8" maxlength="72"></div>
    <label class="checkline"><input type="checkbox" required> موافق على <a href="pages/terms.html">الشروط</a> و<a href="pages/privacy.html">سياسة الخصوصية</a>.</label>
    <div class="form-msg" data-msg role="status" aria-live="polite"></div>
    <button class="btn btn--block" type="submit">إنشاء الحساب</button>
  </form>
  <p class="auth-alt">عندك حساب؟ <a href="login.html">سجّل الدخول</a></p>
</div></div>"""
    return _shell("signup.html", "إنشاء حساب", "أنشئ حسابك في قبل ما تشتري لحفظ المفضلة والمقارنات على كل أجهزتك.", body)

def login():
    body = f"""<div class="wrap"><div class="auth-card">
  <h1>تسجيل الدخول</h1>
  <p class="lede">ادخل عشان تلاقي مفضلتك ومقارناتك محفوظة.</p>
  {_warn()}
  <form data-form="login" novalidate>
    <div class="field"><label for="li-email">البريد الإلكتروني</label>
      <input class="input" id="li-email" type="email" autocomplete="email" required placeholder="name@example.com"></div>
    <div class="field"><label for="li-password">كلمة السر</label>
      <input class="input" id="li-password" type="password" autocomplete="current-password" required></div>
    <div class="form-msg" data-msg role="status" aria-live="polite"></div>
    <button class="btn btn--block" type="submit">تسجيل الدخول</button>
  </form>
  <p class="auth-alt"><a href="forgot-password.html">نسيت كلمة السر؟</a> · <a href="signup.html">حساب جديد</a></p>
</div></div>"""
    return _shell("login.html", "تسجيل الدخول", "تسجيل الدخول لحسابك في قبل ما تشتري.", body)

def forgot():
    body = f"""<div class="wrap"><div class="auth-card">
  <h1>استعادة كلمة السر</h1>
  <p class="lede">اكتب بريدك وهنبعتلك رابط لإعادة تعيين كلمة السر. الرابط صالح لمدة محدودة ومستخدم مرة واحدة.</p>
  <div class="hint" style="margin-bottom:14px">لو الرسالة ما وصلتش في صندوق الوارد، بصّ في مجلد الرسائل غير المرغوب فيها (Spam).</div>
  {_warn()}
  <form data-form="forgot" novalidate>
    <div class="field"><label for="fp-email">البريد الإلكتروني</label>
      <input class="input" id="fp-email" type="email" autocomplete="email" required placeholder="name@example.com"></div>
    <div class="form-msg" data-msg role="status" aria-live="polite"></div>
    <button class="btn btn--block" type="submit">ابعت رابط الاستعادة</button>
  </form>
  <p class="auth-alt"><a href="login.html">رجوع لتسجيل الدخول</a></p>
</div></div>"""
    return _shell("forgot-password.html", "استعادة كلمة السر", "استعد كلمة سر حسابك في قبل ما تشتري.", body)

def reset():
    body = f"""<div class="wrap"><div class="auth-card">
  <h1>كلمة سر جديدة</h1>
  <p class="lede">اختار كلمة سر جديدة قوية. الرابط بيتفتح مرة واحدة.</p>
  <div class="form-msg" data-reset-status role="status" aria-live="polite"></div>
  <form data-form="reset" novalidate>
    <div class="field"><label for="rp-password">كلمة السر الجديدة</label>
      <input class="input" id="rp-password" type="password" autocomplete="new-password" required minlength="8" maxlength="72"></div>
    <div class="field"><label for="rp-password2">تأكيد كلمة السر</label>
      <input class="input" id="rp-password2" type="password" autocomplete="new-password" required minlength="8" maxlength="72"></div>
    <div class="form-msg" data-msg role="status" aria-live="polite"></div>
    <button class="btn btn--block" type="submit">احفظ كلمة السر</button>
  </form>
</div></div>"""
    return _shell("reset-password.html", "تعيين كلمة سر جديدة", "عيّن كلمة سر جديدة لحسابك.", body)

def confirm():
    body = f"""<div class="wrap"><div class="auth-card center">
  <h1>تأكيد الحساب</h1>
  <p class="lede">بنأكد بريدك…</p>
  <div class="form-msg" data-confirm-status role="status" aria-live="polite"></div>
  <div class="row mt-3" style="justify-content:center"><a class="btn" href="account.html">حسابي</a><a class="btn btn--ghost" href="login.html">تسجيل الدخول</a></div>
</div></div>
<script>
(function(){{
  var el=document.querySelector("[data-confirm-status]");
  var h=location.hash||"";
  if(h.indexOf("access_token")>-1){{
    var p=new URLSearchParams(h.slice(1));
    try{{localStorage.setItem("qmt-session",JSON.stringify({{access_token:p.get("access_token"),refresh_token:p.get("refresh_token"),expires_at:Date.now()+(+ (p.get("expires_in")||3600))*1000-30000,user:null}}));}}catch(e){{}}
    el.textContent="تم تأكيد بريدك. الحساب نشط.";el.className="form-msg show ok";
  }} else if(!location.search){{
    el.textContent="لو وصلت هنا من رابط تأكيد، جرّب تفتحه تاني من البريد.";el.className="form-msg show err";
  }}
}})();
</script>"""
    return _shell("confirm.html", "تأكيد الحساب", "تأكيد بريد حسابك في قبل ما تشتري.", body)

def account():
    body = f"""<div class="wrap"><div class="auth-card" data-account>
  <h1>حسابي</h1>
  <p class="lede">بياناتك ومفضلتك.</p>
  {_warn()}
  <div class="box"><h3>البيانات</h3>
    <p class="small muted">البريد</p><p><b data-account-email>—</b></p>
    <p class="small muted">الاسم</p><p><b data-account-name>—</b></p>
    <p class="small muted">تاريخ التسجيل</p><p><b data-account-since>—</b></p>
    <p class="small muted">منتجات في المفضلة</p><p><b data-account-favs>—</b></p>
  </div>
  <h3 class="mt-3">تغيير كلمة السر</h3>
  <form data-form="change-password" novalidate>
    <div class="field"><label for="cp-password">كلمة السر الجديدة</label><input class="input" id="cp-password" type="password" autocomplete="new-password" required minlength="8" maxlength="72"></div>
    <div class="field"><label for="cp-password2">تأكيد كلمة السر</label><input class="input" id="cp-password2" type="password" autocomplete="new-password" required minlength="8" maxlength="72"></div>
    <div class="form-msg" data-msg role="status" aria-live="polite"></div>
    <button class="btn btn--soft" type="submit">تغيير كلمة السر</button>
  </form>
  <div class="divider"></div>
  <div class="row between">
    <button class="btn btn--ghost btn--sm" type="button" data-signout>تسجيل الخروج</button>
    <button class="btn btn--ghost btn--sm" type="button" data-delete-account>حذف الحساب</button>
  </div>
  <p class="small muted mt-2">حذف الحساب نهائي وبيمسح بياناتك (بريد، مفضلة). مش ممكن الرجوع فيه.</p>
</div></div>"""
    return _shell("account.html", "حسابي", "بيانات حسابك ومفضلتك.", body)


def admin():
    body = """<div class="wrap admin">
  <h1>لوحة التحكم</h1>
  <p class="lede">صفحة فريق الموقع: مراجعة رسائل الزوار، إدارة الأعضاء والصلاحيات، وإعلان الموقع. الصلاحيات متطبقة في قاعدة البيانات نفسها — أي حد يفتح الصفحة من غير حساب مشرف مش هيشوف ولا هيقدر يغيّر حاجة.</p>
  <div class="box warn" data-admin-gate>
    <h3>الدخول للمشرفين بس</h3>
    <p data-gate-reason>سجّل الدخول بحساب مشرف.</p>
    <div class="row mt-2"><a class="btn" href="login.html">تسجيل الدخول</a></div>
  </div>
  <div class="hidden" data-admin-app>
    <section class="admin-sec">
      <h2>نظرة سريعة</h2>
      <div class="stats" data-admin-stats></div>
    </section>
    <section class="admin-sec">
      <h2>أداء الموقع</h2>
      <p class="muted">أرقام من موقعنا نفسه: بدون كوكيز وبدون تخزين أي بيانات شخصية. بتتسجل زيارة الصفحة، البحث، استخدام الأداة، ضغط رابط المنتج، والمشاركة.</p>
      <div class="row" style="gap:8px;flex-wrap:wrap;margin:10px 0">
        <button class="btn btn--sm btn--ghost" type="button" data-days="7">٧ أيام</button>
        <button class="btn btn--sm btn--ghost" type="button" data-days="30">٣٠ يوم</button>
        <button class="btn btn--sm btn--ghost" type="button" data-days="90">٩٠ يوم</button>
      </div>
      <div class="form-msg" data-analytics-msg role="status" aria-live="polite"></div>
      <div class="stats" data-analytics-stats></div>
      <div class="admin-cols">
        <div><h3 class="admin-h3">أكثر الصفحات</h3><ol class="admin-list" data-top-pages></ol></div>
        <div><h3 class="admin-h3">أكثر المنتجات نقرًا</h3><ol class="admin-list" data-top-products></ol></div>
        <div><h3 class="admin-h3">أكثر الأدوات استخدامًا</h3><ol class="admin-list" data-top-tools></ol></div>
        <div><h3 class="admin-h3">أكثر الكلمات بحثًا</h3><ol class="admin-list" data-top-searches></ol></div>
        <div><h3 class="admin-h3">مصادر الزيارات</h3><ol class="admin-list" data-top-refs></ol></div>
      </div>
    </section>
    <section class="admin-sec">
      <h2>رسائل الزوار</h2>
      <p class="muted">بتوصل من فورم التواصل في الموقع. تقدر تعلّمها مقروءة أو تم الرد أو سبام، أو تحذفها.</p>
      <div class="form-msg" data-inbox-msg role="status" aria-live="polite"></div>
      <div class="table-scroll"><table class="admin-table">
        <thead><tr><th>المرسل</th><th>النوع / التاريخ</th><th>الرسالة</th><th>الحالة</th><th>إجراءات</th></tr></thead>
        <tbody data-msg-rows></tbody>
      </table></div>
    </section>
    <section class="admin-sec">
      <h2>الأعضاء</h2>
      <p class="muted">تقدر تخلي عضو مشرف أو تشيله. مش مسموح تغيّر دورك بنفسك — عشان مايتقفلش باب الإدارة بالغلط.</p>
      <div class="form-msg" data-users-msg role="status" aria-live="polite"></div>
      <div class="table-scroll"><table class="admin-table">
        <thead><tr><th>العضو</th><th>الدور</th><th>تاريخ التسجيل</th><th>إجراء</th></tr></thead>
        <tbody data-user-rows></tbody>
      </table></div>
    </section>
    <section class="admin-sec">
      <h2>إعلان الموقع</h2>
      <p class="muted">شريط إعلان يظهر أعلى الصفحات لما يبقى مفعّل. القيمة JSON: <code>{"enabled": true, "text": "..."}</code></p>
      <textarea class="input" rows="5" data-announcement spellcheck="false"></textarea>
      <div class="form-msg" data-settings-msg role="status" aria-live="polite"></div>
      <button class="btn mt-2" type="button" data-save-announcement>حفظ الإعلان</button>
    </section>
  </div>
</div>"""
    return _shell("admin.html", "لوحة التحكم", "لوحة تحكم فريق قبل ما تشتري.", body, extra_scripts=("auth", "admin"))
