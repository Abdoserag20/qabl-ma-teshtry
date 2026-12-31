/* قبل ما تشتري — instant search over a static index */
(function () {
  "use strict";
  var form = document.querySelector("[data-search]");
  if (!form) return;
  var input = form.querySelector("input[type=search], input[name=q]");
  var box = form.querySelector("[data-search-results]");
  var base = document.documentElement.getAttribute("data-base") || "";
  var index = null, loading = false, active = -1, items = [];

  var AR = /[\u064B-\u0652\u0670\u0640]/g;
  function norm(s) {
    return (s || "").toString().toLowerCase()
      .replace(AR, "")
      .replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/ؤ/g, "و").replace(/ئ/g, "ي")
      .replace(/[^\p{L}\p{N}\s]/gu, " ").replace(/\s+/g, " ").trim();
  }
  function load() {
    if (index || loading) return Promise.resolve(index);
    loading = true;
    return fetch(base + "search-index.json", { credentials: "omit" })
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (d) {
        index = d.map(function (it) { return { t: it.t, u: base + it.u, k: it.k, s: it.s || "", n: norm(it.t + " " + (it.s || "") + " " + (it.g || "")) }; });
        loading = false; return index;
      })
      .catch(function () { loading = false; index = []; return index; });
  }
  var LABEL = { p: "منتج", a: "دليل", g: "صفحة" };
  function render(q) {
    var nq = norm(q);
    if (!box) return;
    if (!nq || nq.length < 2) { box.classList.remove("open"); box.innerHTML = ""; return; }
    var terms = nq.split(" ");
    items = index.filter(function (it) {
      return terms.every(function (t) { return it.n.indexOf(t) > -1; });
    }).slice(0, 9);
    if (!items.length) {
      box.innerHTML = '<div class="empty">مفيش نتائج لـ«' + q.replace(/[<>&]/g, "") + '». جرّب كلمة أعم: غسالة، ثلاجة، تكييف.</div>';
      box.classList.add("open"); return;
    }
    box.innerHTML = items.map(function (it, i) {
      return '<a href="' + it.u + '" data-i="' + i + '"><span class="sr-type">' + (LABEL[it.k] || "صفحة") + '</span><span><span class="sr-title">' + it.t.replace(/[<>&]/g, "") + '</span><span class="sr-sub">' + (it.s || "").replace(/[<>&]/g, "") + '</span></span></a>';
    }).join("");
    box.classList.add("open"); active = -1;
  }
  function go(i) { if (items[i]) window.location.href = items[i].u; }
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (active > -1) { go(active); return; }
    var q = input.value.trim();
    if (q) window.location.href = base + "search.html?q=" + encodeURIComponent(q);
  });
  input.addEventListener("focus", function () { load().then(function () { if (input.value) render(input.value); }); });
  input.addEventListener("input", function () { load().then(function () { render(input.value); }); });
  input.addEventListener("keydown", function (e) {
    if (!box || !box.classList.contains("open")) return;
    var links = box.querySelectorAll("a");
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      active += e.key === "ArrowDown" ? 1 : -1;
      if (active < 0) active = links.length - 1;
      if (active >= links.length) active = 0;
      links.forEach(function (l, i) { l.style.background = i === active ? "var(--surface-3)" : ""; });
    } else if (e.key === "Enter" && active > -1) { e.preventDefault(); go(active); }
    else if (e.key === "Escape") { box.classList.remove("open"); input.blur(); }
  });
  document.addEventListener("click", function (e) {
    if (!form.contains(e.target) && box) box.classList.remove("open");
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement !== input && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      e.preventDefault(); input.focus();
    }
  });
})();
