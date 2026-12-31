/* contact form: posts to Supabase when configured, otherwise opens the mail client */
(function () {
  "use strict";
  var form = document.querySelector("[data-contact-form]");
  if (!form) return;
  var msg = form.querySelector("[data-contact-msg]");
  var EMAIL = "abdoserag100@gmail.com";
  function show(text, kind) {
    msg.textContent = text;
    msg.className = "form-msg show " + (kind || "ok");
  }
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (!form.checkValidity()) { show("راجع الحقول الناقصة: الاسم، بريد صحيح، رسالة ١٠ حروف على الأقل، والموافقة.", "err"); return; }
    var d = new FormData(form);
    var payload = {
      name: (d.get("name") || "").toString().trim(),
      email: (d.get("email") || "").toString().trim(),
      topic: (d.get("topic") || "other").toString(),
      page_url: (d.get("page_url") || "").toString().trim(),
      message: (d.get("message") || "").toString().trim()
    };
    var cfg = window.QMT_SUPABASE || {};
    var btn = form.querySelector("button[type=submit]");
    if (cfg.url && cfg.anonKey) {
      btn.disabled = true; btn.textContent = "بيتبعت…";
      fetch(cfg.url.replace(/\/$/, "") + "/rest/v1/contact_messages", {
        method: "POST",
        headers: { "Content-Type": "application/json", apikey: cfg.anonKey, Authorization: "Bearer " + cfg.anonKey, Prefer: "return=minimal" },
        body: JSON.stringify(payload)
      }).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        form.reset(); show("وصلت الرسالة. شكرًا — هيرد عليك في أقرب وقت.", "ok");
      }).catch(function () {
        show("مش قادر أبعت الرسالة دلوقتي. استخدم البريد المباشر تحت.", "err");
      }).then(function () { btn.disabled = false; btn.textContent = "ابعت الرسالة"; });
      return;
    }
    var body = "الاسم: " + payload.name + "\nالبريد: " + payload.email + "\nالنوع: " + payload.topic +
      (payload.page_url ? "\nالصفحة: " + payload.page_url : "") + "\n\n" + payload.message;
    window.location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent("رسالة من موقع قبل ما تشتري") + "&body=" + encodeURIComponent(body);
    show("هيتم فتح برنامج البريد عندك والرسالة جاهزة للإرسال.", "ok");
  });
})();
