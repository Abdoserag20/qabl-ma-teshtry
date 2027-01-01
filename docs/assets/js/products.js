/* قبل ما تشتري — product listing: filters, sort, compare table */
(function () {
  "use strict";
  var dataEl = document.getElementById("products-data");
  if (!dataEl) return;
  var PRODUCTS = [];
  try { PRODUCTS = JSON.parse(dataEl.textContent); } catch (e) { return; }
  var base = document.documentElement.getAttribute("data-base") || "";
  var grid = document.querySelector("[data-products]");
  var countEl = document.querySelector("[data-products-count]");
  var emptyEl = document.querySelector("[data-products-empty]");
  var PAGE = 12;
  var moreWrap = null;
  var state = { cat: "all", brand: "all", spec: "all", q: "", sort: "featured" };

  function txt(p) { return (p.name + " " + p.brand + " " + (p.model || "") + " " + (p.summary || "") + " " + (p.tags || []).join(" ")).toLowerCase(); }
  function norm(s) {
    return (s || "").toLowerCase().replace(/[أإآ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/[^\p{L}\p{N}\s]/gu, " ").replace(/\s+/g, " ").trim();
  }
  function esc(s) { return (s || "").toString().replace(/[<>&"]/g, function (c) { return { "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" }[c]; }); }

  function card(p) {
    var specs = (p.specs_short || []).slice(0, 3).map(function (s) { return '<span class="spec">' + esc(s) + "</span>"; }).join("");
    var rating = p.rating ? '<span class="rating"><span class="stars" aria-hidden="true">★</span><b>' + esc(p.rating.value) + "</b><span>/٥</span><span class=\"muted\">(" + esc(p.rating.count) + ")</span></span>" : "";
    var img = p.image ? '<img src="' + base + esc(p.image) + '" alt="' + esc(p.name) + '" loading="lazy" width="400" height="300">' : '<div class="ph">صورة المنتج على أمازون</div>';
    return '<article class="product reveal">' +
      '<div class="product-media">' + img + (p.badge ? '<span class="badge ' + (p.badge_class || "") + '">' + esc(p.badge) + "</span>" : "") + "</div>" +
      '<div class="product-body">' +
      '<span class="product-brand">' + esc(p.brand) + "</span>" +
      '<h3 class="product-title"><a href="' + base + "products/" + esc(p.slug) + '.html">' + esc(p.name) + "</a></h3>" +
      '<div class="product-specs">' + specs + "</div>" +
      '<div class="product-foot">' + rating +
      '<button class="icon-btn" data-fav="' + esc(p.id) + '" aria-pressed="false" aria-label="أضف ' + esc(p.name) + ' للمفضلة" title="المفضلة"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 20s-7-4.4-7-9a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 4.6-7 9-7 9Z"/></svg></button>' +
      '<button class="icon-btn" data-cmp="' + esc(p.id) + '" aria-pressed="false" aria-label="أضف ' + esc(p.name) + ' للمقارنة" title="المقارنة"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 7h16M4 12h10M4 17h6"/></svg></button>' +
      "</div></div></article>";
  }
  function ensureMore() {
    if (!grid || moreWrap) return;
    moreWrap = document.createElement("div");
    moreWrap.className = "row mt-3";
    moreWrap.style.justifyContent = "center";
    moreWrap.innerHTML = '<button class="btn btn--ghost" type="button" data-more>شوف المزيد</button>';
    grid.parentNode.insertBefore(moreWrap, grid.nextSibling);
  }
  function render() {
    if (!grid) return;
    var nq = norm(state.q);
    var list = PRODUCTS.filter(function (p) {
      if (state.cat !== "all" && p.category !== state.cat) return false;
      if (state.brand !== "all" && p.brand !== state.brand) return false;
      if (state.spec !== "all" && (p.tags || []).indexOf(state.spec) === -1) return false;
      if (nq && norm(txt(p)).indexOf(nq) === -1) return false;
      return true;
    });
    var sorters = {
      featured: function (a, b) { return (a.order || 99) - (b.order || 99); },
      rating: function (a, b) { return (b.rating ? +b.rating.value : 0) - (a.rating ? +a.rating.value : 0); },
      newest: function (a, b) { return (b.added || "").localeCompare(a.added || ""); },
      name: function (a, b) { return a.name.localeCompare(b.name, "ar"); }
    };
    list.sort(sorters[state.sort] || sorters.featured);
    var shown = list.slice(0, state.limit || PAGE);
    grid.innerHTML = shown.map(card).join("");
    ensureMore();
    if (moreWrap) moreWrap.classList.toggle("hidden", shown.length >= list.length);
    if (countEl) countEl.textContent = list.length;
    if (emptyEl) emptyEl.classList.toggle("hidden", list.length > 0);
    document.dispatchEvent(new CustomEvent("qmt:products-rendered"));
    if (window.qmt && window.qmt.reveal) window.qmt.reveal(grid);
  }
  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-more]")) { state.limit = (state.limit || PAGE) + PAGE; render(); return; }
    var b = e.target.closest("[data-filter]");
    if (!b) return;
    var key = b.getAttribute("data-filter"), val = b.getAttribute("data-value");
    state[key] = val;
    state.limit = PAGE;
    document.querySelectorAll('[data-filter="' + key + '"]').forEach(function (x) { x.classList.toggle("is-on", x === b); x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
    render();
  });
  document.addEventListener("change", function (e) {
    var s = e.target.closest("select[data-filter]");
    if (!s) return;
    state[s.getAttribute("data-filter")] = s.value;
    state.limit = PAGE;
    render();
  });
  document.addEventListener("input", function (e) {
    if (e.target.matches("[data-product-search]")) { state.q = e.target.value; state.limit = PAGE; render(); }
    if (e.target.matches("[data-product-sort]")) { state.sort = e.target.value; state.limit = PAGE; render(); }
  });
  document.addEventListener("qmt:store", function () {
    document.querySelectorAll("[data-fav],[data-cmp]").forEach(function (b) {
      var id = b.getAttribute("data-fav") || b.getAttribute("data-cmp");
      var on = b.hasAttribute("data-fav") ? window.qmt.store.isFav(id) : window.qmt.store.inCmp(id);
      b.classList.toggle("is-on", on); b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  });
  render();
  document.dispatchEvent(new CustomEvent("qmt:store"));
})();
