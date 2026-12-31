/* قبل ما تشتري — radar page: aggregate numbers from our own site only. */
(function () {
  "use strict";
  var CFG = window.QMT_SUPABASE || {};
  var MAP = window.QMT_RADAR_MAP || {};
  var host = document.querySelector("[data-radar]");
  if (!host || !CFG.url || !CFG.anonKey) return;
  var days = 30;

  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c];
    });
  }
  function linkFor(item) {
    if (item.product_id && MAP[item.product_id]) {
      var p = MAP[item.product_id];
      return { href: p.u, name: p.n };
    }
    if (item.path) {
      if (item.path.indexOf("/qabl-ma-teshtry/") !== 0) return null;
      var path = item.path.replace(/^\/qabl-ma-teshtry\//, "");
      if (!path || path === "") return { href: "index.html", name: "الصفحة الرئيسية" };
      var known = MAP["path:" + path];
      return { href: path, name: known ? known.n : path.replace(/\.html$/, "").replace(/-/g, " ") };
    }
    return null;
  }
  function fill(sel, rows, kind) {
    var el = document.querySelector(sel);
    if (!el) return;
    if (!rows || !rows.length) {
      el.innerHTML = '<li class="radar-empty">مفيش بيانات كفاية لسه — القائمة بتتكوّن من زيارات الموقع الحقيقية، وهتظهر أول ما يبقى فيه زيارات.</li>';
      return;
    }
    var max = rows[0].n || 1;
    el.innerHTML = rows.map(function (r, i) {
      var t = kind === "search" ? { href: "search.html?q=" + encodeURIComponent(r.q || ""), name: r.q } : linkFor(r);
      if (!t) return "";
      var pct = Math.max(6, Math.round((r.n / max) * 100));
      return '<li><a href="' + esc(t.href) + '"><span class="rk">' + (i + 1) + "</span>" +
        '<span class="rn">' + esc(t.name) + "</span>" +
        '<span class="rbar" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
        '<span class="rc">' + esc(r.n) + "</span></a></li>";
    }).join("");
  }
  function load() {
    fetch(CFG.url.replace(/\/$/, "") + "/rest/v1/rpc/public_radar", {
      method: "POST",
      headers: { "Content-Type": "application/json", apikey: CFG.anonKey, Authorization: "Bearer " + CFG.anonKey },
      body: JSON.stringify({ days: days })
    }).then(function (r) { return r.json(); }).then(function (d) {
      var stamp = document.querySelector("[data-radar-stamp]");
      if (stamp) stamp.textContent = d.updated_at || "";
      var v = document.querySelector("[data-radar-views]");
      if (v) v.textContent = d.views || 0;
      fill("[data-radar-pages]", d.top_pages, "page");
      fill("[data-radar-products]", d.top_products, "product");
      fill("[data-radar-searches]", d.top_searches, "search");
    }).catch(function () {
      var el = document.querySelector("[data-radar-pages]");
      if (el) el.innerHTML = '<li class="radar-empty">تعذّر تحميل الأرقام دلوقتي.</li>';
    });
  }
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-radar-days]");
    if (!b) return;
    days = parseInt(b.getAttribute("data-radar-days"), 10) || 30;
    Array.prototype.forEach.call(document.querySelectorAll("[data-radar-days]"), function (x) { x.classList.remove("is-on"); });
    b.classList.add("is-on");
    load();
  });
  load();
})();
