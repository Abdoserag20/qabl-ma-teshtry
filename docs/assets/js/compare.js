/* compare bar, compare table, favorites list — all from products-index.json */
(function () {
  "use strict";
  var base = document.documentElement.getAttribute("data-base") || "";
  var cache = null;
  function toast(m, t) { if (window.qmt && window.qmt.toast) window.qmt.toast(m, t); }
  function load() {
    if (cache) return Promise.resolve(cache);
    return fetch(base + "products-index.json", { credentials: "omit" })
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (d) { cache = d; return d; })
      .catch(function () { cache = []; return cache; });
  }
  function esc(s) { return (s == null ? "" : String(s)).replace(/[<>&"]/g, function (c) { return { "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" }[c]; }); }
  function byId(list, ids) { return ids.map(function (id) { return list.filter(function (p) { return p.id === id; })[0]; }).filter(Boolean); }

  function paintBar(list) {
    var bar = document.querySelector("[data-compare-bar]");
    var host = document.querySelector("[data-compare-picked]");
    if (!bar || !host) return;
    var ids = window.qmt.store.cmp();
    bar.classList.toggle("show", ids.length > 0);
    var items = byId(list, ids);
    host.innerHTML = items.map(function (p) {
      return '<span class="chip">' + esc(p.name) + '<button type="button" data-remove="' + esc(p.id) + '" aria-label="شيل ' + esc(p.name) + '">✕</button></span>';
    }).join("");
  }
  function paintTable(list) {
    var host = document.querySelector("[data-compare-table]");
    if (!host) return;
    var ids = window.qmt.store.cmp();
    var empty = document.querySelector("[data-compare-empty]");
    if (empty) empty.classList.toggle("hidden", ids.length > 0);
    var items = byId(list, ids);
    if (!items.length) { host.innerHTML = ""; return; }
    var keys = [];
    items.forEach(function (p) {
      Object.keys(p.specs || {}).forEach(function (k) { if (keys.indexOf(k) === -1) keys.push(k); });
    });
    var head = '<tr><th>المواصفة</th>' + items.map(function (p) {
      return '<th><a href="' + base + "products/" + esc(p.slug) + '.html">' + esc(p.name) + "</a><div class=\"small muted\">" + esc(p.brand) + "</div></th>";
    }).join("") + "</tr>";
    var rows = keys.map(function (k) {
      return "<tr><th>" + esc(k) + "</th>" + items.map(function (p) {
        return "<td>" + esc((p.specs || {})[k] || "—") + "</td>";
      }).join("") + "</tr>";
    }).join("");
    var tags = items.some(function (p) { return (p.tags || []).length; }) ? '<tr><th>نوع/خاصية</th>' + items.map(function (p) {
      return "<td>" + esc((p.tags || []).join(", ") || "—") + "</td>";
    }).join("") + "</tr>" : "";
    host.innerHTML = '<div class="prose"><table>' + head + tags + rows + "</table></div>" +
      '<p class="small muted">المواصفات من صفحات المصنّع وأمازون. السعر مش موجود هنا لأنه بيتغير — افتح صفحة المنتج.</p>';
  }
  function paintFavs(list) {
    var host = document.querySelector("[data-favorites]");
    if (!host) return;
    var ids = window.qmt.store.fav();
    var items = byId(list, ids);
    var empty = document.querySelector("[data-favorites-empty]");
    if (empty) empty.classList.toggle("hidden", items.length > 0);
    host.innerHTML = items.map(function (p) {
      var img = p.image ? '<img src="' + base + esc(p.image) + '" alt="' + esc(p.name) + '" loading="lazy" width="400" height="300">' : '<div class="ph">صورة المنتج</div>';
      return '<article class="product"><div class="product-media">' + img + '</div><div class="product-body">' +
        '<span class="product-brand">' + esc(p.brand) + "</span>" +
        '<h3 class="product-title"><a href="' + base + "products/" + esc(p.slug) + '.html">' + esc(p.name) + "</a></h3>" +
        '<div class="product-foot"><button class="icon-btn" data-remove-fav="' + esc(p.id) + '" aria-label="شيل من المفضلة">✕</button></div></div></article>';
    }).join("");
  }
  function refresh() {
    load().then(function (list) { paintBar(list); paintTable(list); paintFavs(list); if (window.qmt && window.qmt.reveal) window.qmt.reveal(); });
  }
  document.addEventListener("click", function (e) {
    var more = e.target.closest("[data-cmp-more]");
    if (more) {
      var box = document.getElementById("cmp-more");
      if (box) box.removeAttribute("hidden");
      more.parentNode.remove();
      return;
    }
    var r = e.target.closest("[data-remove]");
    if (r) { window.qmt.store.toggleCmp(r.getAttribute("data-remove")); refresh(); return; }
    var rf = e.target.closest("[data-remove-fav]");
    if (rf) { window.qmt.store.toggleFav(rf.getAttribute("data-remove-fav")); refresh(); return; }
    if (e.target.closest("[data-compare-clear]")) { window.qmt.store.clearCmp(); refresh(); }
  });
  document.addEventListener("qmt:store", refresh);
  refresh();
})();
