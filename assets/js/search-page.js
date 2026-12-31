/* full search results page */
(function () {
  "use strict";
  var host = document.querySelector("[data-search-page-results]");
  if (!host) return;
  var base = document.documentElement.getAttribute("data-base") || "";
  var params = new URLSearchParams(location.search);
  var q = (params.get("q") || "").trim();
  var input = document.querySelector("[data-search] input[name=q]");
  if (input && q) input.value = q;
  function norm(s) {
    return (s || "").toLowerCase().replace(/[أإآ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/[^\p{L}\p{N}\s]/gu, " ").replace(/\s+/g, " ").trim();
  }
  if (!q) { host.innerHTML = '<div class="box"><h3>اكتب كلمة في البحث</h3><p>مثال: غسالة ٨ كيلو، ثلاجة نوفروست، تكييف إنفرتر.</p></div>'; return; }
  fetch(base + "search-index.json", { credentials: "omit" }).then(function (r) { return r.json(); }).then(function (list) {
    var terms = norm(q).split(" ");
    var hits = list.filter(function (it) {
      var hay = norm(it.t + " " + (it.s || "") + " " + (it.g || ""));
      return terms.every(function (t) { return hay.indexOf(t) > -1; });
    });
    if (!hits.length) {
      host.innerHTML = '<div class="box warn"><h3>مفيش نتائج لـ«' + q.replace(/[<>&]/g, "") + '»</h3><p>جرّب كلمة أعم أو شوف <a href="guides.html">كل الأدلة</a>.</p></div>';
      return;
    }
    var L = { p: "منتج", a: "دليل", g: "صفحة" };
    host.innerHTML = '<p class="muted small">' + hits.length + ' نتيجة</p><div class="grid grid-2">' + hits.map(function (it) {
      return '<a class="card" href="' + base + it.u + '"><div class="card-meta"><span class="badge">' + (L[it.k] || "صفحة") + "</span></div><h3>" + it.t.replace(/[<>&]/g, "") + "</h3><p>" + (it.s || "").replace(/[<>&]/g, "") + "</p></a>";
    }).join("") + "</div>";
  }).catch(function () {
    host.innerHTML = '<div class="box warn"><h3>البحث مش متاح دلوقتي</h3><p>جرّب تحديث الصفحة أو استخدم <a href="guides.html">الأدلة</a>.</p></div>';
  });
})();
