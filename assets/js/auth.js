/* قبل ما تشتري — auth + account (Supabase REST, no SDK) */
(function () {
  "use strict";
  var CFG = window.QMT_SUPABASE || {};
  var base = document.documentElement.getAttribute("data-base") || "";
  var KEY = "qmt-session";
  function $(s, c) { return (c || document).querySelector(s); }
  function toast(m, t) { if (window.qmt && window.qmt.toast) window.qmt.toast(m, t); }
  function readSession() {
    try { var s = JSON.parse(localStorage.getItem(KEY)); return s && s.access_token ? s : null; } catch (e) { return null; }
  }
  function saveSession(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function clearSession() { try { localStorage.removeItem(KEY); } catch (e) {} }
  function expiresAt(exp) { return Date.now() + (exp || 3600) * 1000 - 30000; }

  function ready() { return !!(CFG.url && CFG.anonKey); }
  function headers(token) {
    var h = { "Content-Type": "application/json", apikey: CFG.anonKey };
    h.Authorization = "Bearer " + (token || CFG.anonKey);
    return h;
  }
  function call(path, opts) {
    if (!ready()) return Promise.reject(new Error("not_configured"));
    opts = opts || {};
    return fetch(CFG.url.replace(/\/$/, "") + path, {
      method: opts.method || "GET",
      headers: headers(opts.token),
      body: opts.body ? JSON.stringify(opts.body) : undefined
    }).then(function (r) {
      return r.text().then(function (t) {
        var d = {};
        try { d = t ? JSON.parse(t) : {}; } catch (e) { d = { raw: t }; }
        if (!r.ok) { var err = new Error((d && (d.error_description || d.msg || d.message || d.error)) || ("HTTP " + r.status)); err.status = r.status; err.data = d; throw err; }
        return d;
      });
    });
  }
  function store(res) {
    if (!res || !res.access_token) return res;
    saveSession({ access_token: res.access_token, refresh_token: res.refresh_token, expires_at: expiresAt(res.expires_in), user: res.user });
    return res;
  }
  function refreshIfNeeded() {
    var s = readSession();
    if (!s) return Promise.reject(new Error("no_session"));
    if (s.expires_at && Date.now() < s.expires_at) return Promise.resolve(s);
    if (!s.refresh_token) return Promise.reject(new Error("expired"));
    return call("/auth/v1/token?grant_type=refresh_token", { method: "POST", body: { refresh_token: s.refresh_token } })
      .then(store);
  }

  var API = {
    ready: ready,
    session: readSession,
    signUp: function (email, password, name) {
      return call("/auth/v1/signup", { method: "POST", body: { email: email, password: password, data: { full_name: name || "" } } });
    },
    signIn: function (email, password) {
      return call("/auth/v1/token?grant_type=password", { method: "POST", body: { email: email, password: password } }).then(store);
    },
    signOut: function () {
      var s = readSession();
      var done = function () { clearSession(); };
      if (!s) { done(); return Promise.resolve(); }
      return call("/auth/v1/logout", { method: "POST", token: s.access_token }).then(done).catch(done);
    },
    recover: function (email) {
      return call("/auth/v1/recover", { method: "POST", body: { email: email } });
    },
    verify: function (type, tokenHash) {
      return call("/auth/v1/verify", { method: "POST", body: { type: type, token_hash: tokenHash } }).then(store);
    },
    updatePassword: function (pw) {
      return refreshIfNeeded().then(function (s) {
        return call("/auth/v1/user", { method: "PUT", token: s.access_token, body: { password: pw } });
      });
    },
    updateProfile: function (data) {
      return refreshIfNeeded().then(function (s) {
        return call("/rest/v1/profiles?id=eq." + s.user.id, { method: "PATCH", token: s.access_token, body: data });
      });
    },
    deleteAccount: function () {
      return refreshIfNeeded().then(function (s) {
        return call("/rest/v1/rpc/delete_own_account", { method: "POST", token: s.access_token, body: {} });
      }).then(function () { clearSession(); });
    },
    favorites: {
      list: function () {
        return refreshIfNeeded().then(function (s) {
          return call("/rest/v1/favorites?select=product_id", { token: s.access_token }).then(function (rows) {
            return (rows || []).map(function (r) { return r.product_id; });
          });
        });
      },
      add: function (id) {
        return refreshIfNeeded().then(function (s) {
          return call("/rest/v1/favorites", { method: "POST", token: s.access_token, body: { user_id: s.user.id, product_id: id } });
        });
      },
      remove: function (id) {
        return refreshIfNeeded().then(function (s) {
          return call("/rest/v1/favorites?user_id=eq." + s.user.id + "&product_id=eq." + encodeURIComponent(id), { method: "DELETE", token: s.access_token });
        });
      }
    }
  };
  window.QMT_AUTH = API;

  /* ---------- page bindings ---------- */
  function msg(el, text, kind) { if (!el) return; el.textContent = text; el.className = "form-msg show " + (kind || "ok"); }
  function busy(btn, on, label) {
    if (!btn) return;
    btn.disabled = on;
    if (label) btn.textContent = label;
  }
  function pwScore(v) {
    var s = 0;
    if (v.length >= 8) s++;
    if (v.length >= 12) s++;
    if (/[A-Z]/.test(v) && /[a-z]/.test(v)) s++;
    if (/\d/.test(v)) s++;
    if (/[^A-Za-z0-9]/.test(v)) s++;
    return Math.min(4, s);
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (!ready()) {
      var warn = $("[data-auth-warning]");
      if (warn) warn.classList.remove("hidden");
    }

    var signup = $("[data-form=signup]");
    if (signup) {
      var pw = $("#su-password"), meter = $("[data-pw-strength]");
      if (pw && meter) pw.addEventListener("input", function () {
        meter.setAttribute("data-score", pwScore(pw.value));
        meter.firstElementChild.style.width = (pwScore(pw.value) / 4) * 100 + "%";
      });
      signup.addEventListener("submit", function (e) {
        e.preventDefault();
        var m = signup.querySelector("[data-msg]"), btn = signup.querySelector("button[type=submit]");
        if (!signup.checkValidity()) { msg(m, "راجع الحقول: اسم، بريد صحيح، كلمة سر ٨ حروف على الأقل، وموافقة على الشروط.", "err"); return; }
        if (pw.value !== $("#su-password2").value) { msg(m, "كلمتا السر مش متطابقتين.", "err"); return; }
        busy(btn, true, "بيتم الإنشاء…");
        API.signUp($("#su-email").value.trim(), pw.value, $("#su-name").value.trim())
          .then(function (res) {
            if (res && res.access_token) {
              store(res);
              msg(m, "تم إنشاء الحساب وتسجيل الدخول. جاري التحويل…", "ok");
              setTimeout(function () { window.location.href = base + "account.html"; }, 700);
            } else {
              msg(m, "تم إنشاء الحساب. بعتنالك رابط تأكيد على بريدك — افتحه لتنشيط الحساب، وبعدها سجّل الدخول.", "ok");
            }
            signup.reset(); if (meter) meter.setAttribute("data-score", 0);
          })
          .catch(function (err) { msg(m, authError(err), "err"); })
          .then(function () { busy(btn, false, "إنشاء الحساب"); });
      });
    }

    var login = $("[data-form=login]");
    if (login) {
      login.addEventListener("submit", function (e) {
        e.preventDefault();
        var m = login.querySelector("[data-msg]"), btn = login.querySelector("button[type=submit]");
        busy(btn, true, "بيتم الدخول…");
        API.signIn($("#li-email").value.trim(), $("#li-password").value)
          .then(function () { window.location.href = base + "account.html"; })
          .catch(function (err) { msg(m, authError(err), "err"); busy(btn, false, "تسجيل الدخول"); });
      });
    }

    var forgot = $("[data-form=forgot]");
    if (forgot) {
      forgot.addEventListener("submit", function (e) {
        e.preventDefault();
        var m = forgot.querySelector("[data-msg]"), btn = forgot.querySelector("button[type=submit]");
        busy(btn, true, "بيتم الإرسال…");
        API.recover($("#fp-email").value.trim())
          .then(function () { msg(m, "لو البريد ده مسجل عندنا، هيوصلك رابط إعادة تعيين خلال دقائق. راجع أيضًا مجلد الرسائل غير المرغوبة.", "ok"); forgot.reset(); })
          .catch(function (err) { msg(m, authError(err), "err"); })
          .then(function () { busy(btn, false, "ابعت رابط الاستعادة"); });
      });
    }

    var reset = $("[data-form=reset]");
    if (reset) {
      var params = new URLSearchParams(location.search);
      var tokenHash = params.get("token_hash") || params.get("token");
      var type = params.get("type") || "recovery";
      var status = $("[data-reset-status]");
      var ok = false;
      // 1) tokens delivered in the URL fragment (Supabase default email link)
      var hash = (location.hash || "").replace(/^#/, "");
      if (hash.indexOf("access_token") > -1) {
        var hp = new URLSearchParams(hash);
        saveSession({ access_token: hp.get("access_token"), refresh_token: hp.get("refresh_token"),
                      expires_at: expiresAt(+ (hp.get("expires_in") || 3600)), user: null });
        ok = true;
        status.textContent = "الرابط صالح. اكتب كلمة السر الجديدة.";
        status.className = "form-msg show ok";
        history.replaceState(null, "", location.pathname);
      } else if (tokenHash) {
        API.verify(type, tokenHash).then(function () {
          ok = true; status.textContent = "الرابط صالح. اكتب كلمة السر الجديدة."; status.className = "form-msg show ok";
        }).catch(function (err) {
          status.textContent = authError(err); status.className = "form-msg show err";
        });
      } else if (API.session()) {
        ok = true;
      } else {
        status.textContent = "الرابط ناقص أو منتهي. اطلب رابط استعادة جديد من صفحة «نسيت كلمة السر».";
        status.className = "form-msg show err";
      }
      reset.addEventListener("submit", function (e) {
        e.preventDefault();
        var m = reset.querySelector("[data-msg]"), btn = reset.querySelector("button[type=submit]");
        if (!ok) { msg(m, "الرابط غير صالح — اطلب رابط جديد.", "err"); return; }
        var a = $("#rp-password").value, b = $("#rp-password2").value;
        if (a.length < 8) { msg(m, "كلمة السر لازم ٨ حروف على الأقل.", "err"); return; }
        if (a !== b) { msg(m, "كلمتا السر مش متطابقتين.", "err"); return; }
        busy(btn, true, "بيتم الحفظ…");
        API.updatePassword(a).then(function () {
          msg(m, "تم تغيير كلمة السر. تقدر تدخل بيها دلوقتي.", "ok");
          reset.reset();
        }).catch(function (err) { msg(m, authError(err), "err"); })
          .then(function () { busy(btn, false, "احفظ كلمة السر"); });
      });
    }

    var account = $("[data-account]");
    if (account) {
      var s = API.session();
      if (!s) { window.location.href = base + "login.html"; return; }
      var emailEl = $("[data-account-email]"), nameEl = $("[data-account-name]"), sinceEl = $("[data-account-since]");
      if (emailEl) emailEl.textContent = s.user && s.user.email || "—";
      if (nameEl) nameEl.textContent = (s.user && s.user.user_metadata && s.user.user_metadata.full_name) || "—";
      if (sinceEl) sinceEl.textContent = (s.user && s.user.created_at || "").slice(0, 10);
      API.favorites.list().then(function (ids) {
        var c = $("[data-account-favs]"); if (c) c.textContent = ids.length;
        try { localStorage.setItem("qmt-fav", JSON.stringify(ids)); } catch (e) {}
      }).catch(function () {});
      var out = $("[data-signout]");
      if (out) out.addEventListener("click", function () { API.signOut().then(function () { window.location.href = base + "index.html"; }); });
      var del = $("[data-delete-account]");
      if (del) del.addEventListener("click", function () {
        if (!window.confirm("حذف الحساب نهائي ومش ممكن الرجوع فيه. متأكد؟")) return;
        API.deleteAccount().then(function () { toast("اتحذف الحساب"); window.location.href = base + "index.html"; })
          .catch(function () { toast("مش قادر أحذف الحساب دلوقتي", "err"); });
      });
      var cp = $("[data-form=change-password]");
      if (cp) cp.addEventListener("submit", function (e) {
        e.preventDefault();
        var m = cp.querySelector("[data-msg]");
        var a = $("#cp-password").value, b = $("#cp-password2").value;
        if (a.length < 8) { msg(m, "كلمة السر لازم ٨ حروف على الأقل.", "err"); return; }
        if (a !== b) { msg(m, "كلمتا السر مش متطابقتين.", "err"); return; }
        API.updatePassword(a).then(function () { msg(m, "تم تغيير كلمة السر.", "ok"); cp.reset(); })
          .catch(function (err) { msg(m, authError(err), "err"); });
      });
    }
  });

  function authError(err) {
    var m = (err && err.message) || "";
    if (m === "not_configured") return "نظام الحسابات لسه بيتفعّل. جرّب تاني بعد شوية.";
    if (/Invalid login credentials/i.test(m)) return "البريد أو كلمة السر غلط.";
    if (/Email not confirmed/i.test(m)) return "لازم تأكد بريدك الأول — افتح الرابط اللي بعتناه.";
    if (/User already registered/i.test(m)) return "البريد ده متسجل بالفعل. جرّب تسجيل الدخول.";
    if (/Password should be at least/i.test(m)) return "كلمة السر قصيرة — ٨ حروف على الأقل.";
    if (/For security purposes/i.test(m)) return "محاولات كتير في وقت قصير. استنى دقيقة وجرّب تاني.";
    if (/rate limit/i.test(m)) return "عدد المحاولات كبير. استنى شوية وجرّب تاني.";
    if (err && err.status === 429) return "محاولات كتير. استنى شوية.";
    return "حصل خطأ: " + (m || "غير معروف") + ". جرّب تاني أو ابعتلنا من صفحة التواصل.";
  }
})();
