/* قبل ما تشتري — admin dashboard. Every read/write is enforced by Postgres RLS, not by this file. */
(function () {
  "use strict";
  var CFG = window.QMT_SUPABASE || {};
  var KEY = "qmt-session";
  var base = document.documentElement.getAttribute("data-base") || "";
  function $(s, c) { return (c || document).querySelector(s); }
  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c];
    });
  }
  function session() {
    try { var s = JSON.parse(localStorage.getItem(KEY)); return s && s.access_token ? s : null; } catch (e) { return null; }
  }
  function api(path, opts) {
    opts = opts || {};
    var s = session();
    var h = { "Content-Type": "application/json", apikey: CFG.anonKey, Authorization: "Bearer " + ((opts.token || (s && s.access_token)) || CFG.anonKey) };
    if (opts.prefer) h.Prefer = opts.prefer;
    return fetch(CFG.url.replace(/\/$/, "") + path, {
      method: opts.method || "GET",
      headers: h,
      body: opts.body ? JSON.stringify(opts.body) : undefined
    }).then(function (r) {
      return r.text().then(function (t) {
        var d = {};
        try { d = t ? JSON.parse(t) : {}; } catch (e) { d = {}; }
        if (!r.ok) { var err = new Error(d.message || d.error_description || d.hint || ("HTTP " + r.status)); err.status = r.status; err.data = d; throw err; }
        return d;
      });
    });
  }
  function gate(reason) {
    var g = $("[data-admin-gate]"), app = $("[data-admin-app]"), r = $("[data-gate-reason]");
    if (r) r.textContent = reason;
    if (g) g.classList.remove("hidden");
    if (app) app.classList.add("hidden");
  }
  function show() {
    var g = $("[data-admin-gate]"), app = $("[data-admin-app]");
    if (g) g.classList.add("hidden");
    if (app) app.classList.remove("hidden");
  }
  function fail(el, e) {
    if (!el) return;
    el.textContent = "تعذّر التنفيذ: " + (e && e.message ? e.message : "خطأ غير معروف");
    el.className = "form-msg show err";
  }

  var state = { uid: null, users: [], messages: [] };

  function loadStats() {
    return api("/rest/v1/rpc/admin_stats", { method: "POST", body: {} }).then(function (s) {
      var box = $("[data-admin-stats]");
      if (!box) return;
      var cells = [
        ["المستخدمون", s.users], ["مشرفون", s.admins], ["مفضلات محفوظة", s.favorites],
        ["رسائل", s.messages], ["رسائل جديدة", s.new_messages]
      ];
      box.innerHTML = cells.map(function (c) {
        return '<div class="stat"><span class="stat__n">' + esc(c[1]) + '</span><span class="stat__l">' + esc(c[0]) + "</span></div>";
      }).join("");
    });
  }

  function renderMessages() {
    var body = $("[data-msg-rows]");
    if (!body) return;
    if (!state.messages.length) { body.innerHTML = '<tr><td colspan="5" class="muted">مفيش رسائل لسه.</td></tr>'; return; }
    body.innerHTML = state.messages.map(function (m) {
      return "<tr data-id=\"" + esc(m.id) + "\">" +
        "<td><strong>" + esc(m.name) + "</strong><br><span class=\"muted\">" + esc(m.email) + "</span></td>" +
        "<td><span class=\"tag\">" + esc(m.topic || "other") + "</span><br><span class=\"muted\">" + esc((m.created_at || "").slice(0, 16).replace("T", " ")) + "</span></td>" +
        "<td class=\"cell-msg\">" + esc(m.message) + (m.page_url ? '<br><span class="muted">' + esc(m.page_url) + "</span>" : "") + "</td>" +
        "<td><span class=\"pill pill--" + esc(m.status) + "\">" + esc(m.status) + "</span></td>" +
        '<td class="cell-actions">' +
          '<button class="btn btn--sm btn--ghost" data-act="read" data-id="' + esc(m.id) + '">مقروءة</button>' +
          '<button class="btn btn--sm btn--ghost" data-act="replied" data-id="' + esc(m.id) + '">تم الرد</button>' +
          '<button class="btn btn--sm btn--ghost" data-act="spam" data-id="' + esc(m.id) + '">سبام</button>' +
          '<button class="btn btn--sm btn--danger" data-act="delete" data-id="' + esc(m.id) + '">حذف</button>' +
        "</td></tr>";
    }).join("");
  }

  function loadMessages() {
    return api("/rest/v1/contact_messages?select=id,name,email,topic,page_url,message,status,created_at&order=created_at.desc&limit=100")
      .then(function (rows) { state.messages = rows || []; renderMessages(); });
  }

  function renderUsers() {
    var body = $("[data-user-rows]");
    if (!body) return;
    body.innerHTML = state.users.map(function (u) {
      var isSelf = u.id === state.uid;
      return "<tr>" +
        "<td>" + esc(u.full_name || "—") + "<br><span class=\"muted\">" + esc(u.email || "") + "</span></td>" +
        "<td><span class=\"pill pill--" + (u.role === "admin" ? "replied" : "new") + "\">" + esc(u.role) + "</span></td>" +
        "<td>" + esc((u.created_at || "").slice(0, 10)) + "</td>" +
        '<td class="cell-actions">' +
          (isSelf ? '<span class="muted">(أنت)</span>' :
            (u.role === "admin"
              ? '<button class="btn btn--sm btn--ghost" data-role="user" data-id="' + esc(u.id) + '">شيله من الأدمن</button>'
              : '<button class="btn btn--sm btn--ghost" data-role="admin" data-id="' + esc(u.id) + '">خليه أدمن</button>')) +
        "</td></tr>";
    }).join("");
  }

  function loadUsers() {
    return api("/rest/v1/profiles?select=id,email,full_name,role,created_at&order=created_at.desc&limit=200")
      .then(function (rows) { state.users = rows || []; renderUsers(); });
  }

  function loadSettings() {
    return api("/rest/v1/site_settings?select=key,value").then(function (rows) {
      var ta = $("[data-announcement]");
      if (!ta) return;
      var a = (rows || []).filter(function (r) { return r.key === "announcement"; })[0];
      ta.value = a ? JSON.stringify(a.value, null, 2) : '{"enabled": false, "text": ""}';
    });
  }

  function saveAnnouncement() {
    var ta = $("[data-announcement]"), out = $("[data-settings-msg]");
    var val;
    try { val = JSON.parse(ta.value); } catch (e) { out.textContent = "JSON غير صالح."; out.className = "form-msg show err"; return; }
    api("/rest/v1/site_settings?on_conflict=key", {
      method: "POST", prefer: "resolution=merge-duplicates",
      body: [{ key: "announcement", value: val, updated_at: new Date().toISOString() }]
    }).then(function () {
      out.textContent = "اتحفظ."; out.className = "form-msg show ok";
    }).catch(function (e) { fail(out, e); });
  }


  function renderAnalytics(a) {
    var stats = $("[data-analytics-stats]");
    if (stats) {
      stats.innerHTML = [["زيارات", a.views], ["زوار (جلسات)", a.visitors], ["مشاركات", a.shares], ["أيام", a.days]]
        .map(function (c) { return '<div class="stat"><span class="stat__n">' + esc(c[1]) + '</span><span class="stat__l">' + esc(c[0]) + "</span></div>"; }).join("");
    }
    function list(sel, rows, key) {
      var el = $(sel);
      if (!el) return;
      if (!rows || !rows.length) { el.innerHTML = '<li class="muted">مفيش بيانات لسه</li>'; return; }
      el.innerHTML = rows.map(function (r) {
        var label = r[key] == null || r[key] === "" ? "(غير معروف)" : r[key];
        return "<li><b>" + esc(label) + '</b><span class="n">' + esc(r.n) + "</span></li>";
      }).join("");
    }
    list("[data-top-pages]", a.top_pages, "path");
    list("[data-top-products]", a.top_products, "product_id");
    list("[data-top-tools]", a.top_tools, "tool");
    list("[data-top-searches]", a.top_searches, "q");
    list("[data-top-refs]", a.referrers, "host");
  }

  function loadAnalytics(days) {
    return api("/rest/v1/rpc/analytics_summary", { method: "POST", body: { days: days || 7 } })
      .then(renderAnalytics)
      .catch(function (e) { fail($("[data-analytics-msg]"), e); });
  }

  function bind() {
    document.addEventListener("click", function (ev) {
      var b = ev.target.closest("[data-act]");
      if (b) {
        var id = b.getAttribute("data-id"), act = b.getAttribute("data-act"), out = $("[data-inbox-msg]");
        if (act === "delete") {
          if (!window.confirm("حذف الرسالة نهائي؟")) return;
          api("/rest/v1/contact_messages?id=eq." + encodeURIComponent(id), { method: "DELETE" })
            .then(function () { return loadMessages(); }).then(loadStats)
            .catch(function (e) { fail(out, e); });
        } else {
          api("/rest/v1/contact_messages?id=eq." + encodeURIComponent(id), { method: "PATCH", prefer: "return=minimal", body: { status: act } })
            .then(function () { return loadMessages(); }).then(loadStats)
            .catch(function (e) { fail(out, e); });
        }
        return;
      }
      var r = ev.target.closest("[data-role]");
      if (r) {
        var uid = r.getAttribute("data-id"), role = r.getAttribute("data-role"), uout = $("[data-users-msg]");
        api("/rest/v1/rpc/set_user_role", { method: "POST", body: { target_user: uid, new_role: role } })
          .then(function () { return loadUsers(); }).then(loadStats)
          .catch(function (e) { fail(uout, e); });
      }
    });
    document.addEventListener("click", function (ev) {
      var d = ev.target.closest("[data-days]");
      if (!d) return;
      loadAnalytics(parseInt(d.getAttribute("data-days"), 10));
    });
    var save = $("[data-save-announcement]");
    if (save) save.addEventListener("click", saveAnnouncement);
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (!CFG.url || !CFG.anonKey) { gate("إعدادات الحسابات مش متاحة."); return; }
    var s = session();
    if (!s) { gate("سجّل الدخول الأول بحساب مشرف."); return; }
    state.uid = (s.user && s.user.id) || null;
    api("/rest/v1/profiles?select=role&id=eq." + encodeURIComponent(state.uid || "none"))
      .then(function (rows) {
        var role = rows && rows[0] ? rows[0].role : null;
        if (role !== "admin") { gate("الحساب ده مش حساب مشرف، فمفيش بيانات هتظهر له."); return; }
        show(); bind();
        loadStats().catch(function () {});
        loadMessages().catch(function (e) { fail($("[data-inbox-msg]"), e); });
        loadUsers().catch(function (e) { fail($("[data-users-msg]"), e); });
        loadSettings().catch(function () {});
        loadAnalytics(7).catch(function () {});
      })
      .catch(function (e) { gate("مش قادر أتحقق من صلاحيتك: " + (e.message || "خطأ")); });
  });
})();
