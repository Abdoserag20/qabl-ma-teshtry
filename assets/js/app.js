/* قبل ما تشتري — core UI (no dependencies) */
(function () {
  "use strict";
  var root = document.documentElement;
  var BASE = root.getAttribute("data-base") || "";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---------- theme ---------- */
  var THEME_KEY = "qmt-theme";
  function applyTheme(t) {
    root.setAttribute("data-theme", t);
    var meta = $('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", t === "light" ? "#F5F7FB" : "#05070E");
    $$("[data-theme-toggle]").forEach(function (b) {
      b.setAttribute("aria-pressed", t === "light" ? "true" : "false");
      b.setAttribute("aria-label", t === "light" ? "التبديل إلى الوضع الليلي" : "التبديل إلى الوضع النهاري");
    });
  }
  function storedTheme() {
    try { return localStorage.getItem(THEME_KEY); } catch (e) { return null; }
  }
  var urlTheme = (location.search.match(/[?&]theme=(dark|light)/) || [])[1];
  applyTheme(urlTheme || storedTheme() || (window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"));
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-theme-toggle]");
    if (!b) return;
    var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
    applyTheme(next);
    try { localStorage.setItem(THEME_KEY, next); } catch (err) {}
  });
  window.matchMedia("(prefers-color-scheme: light)").addEventListener("change", function (ev) {
    if (!storedTheme()) applyTheme(ev.matches ? "light" : "dark");
  });

  /* ---------- clock (Africa/Cairo, always correct via Intl) ---------- */
  var clocks = $$("[data-clock]");
  if (clocks.length) {
    var timeFmt, dateFmt;
    try {
      timeFmt = new Intl.DateTimeFormat("ar-EG", { timeZone: "Africa/Cairo", hour: "2-digit", minute: "2-digit", hour12: true });
      dateFmt = new Intl.DateTimeFormat("ar-EG", { timeZone: "Africa/Cairo", weekday: "long", day: "numeric", month: "long", year: "numeric" });
    } catch (e) { timeFmt = null; }
    var tick = function () {
      var now = new Date();
      var t = timeFmt ? timeFmt.format(now) : now.toLocaleTimeString("ar-EG");
      var d = dateFmt ? dateFmt.format(now) : now.toLocaleDateString("ar-EG");
      clocks.forEach(function (c) {
        var tEl = $("[data-clock-time]", c), dEl = $("[data-clock-date]", c);
        if (tEl) tEl.textContent = t;
        if (dEl) dEl.textContent = d;
      });
    };
    tick();
    setInterval(tick, 1000);
  }

  /* ---------- sticky header ---------- */
  var header = $(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("is-stuck", window.scrollY > 8); };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---------- mobile drawer ---------- */
  var drawer = $("[data-drawer]");
  var drawerBtn = $("[data-drawer-toggle]");
  if (drawer && drawerBtn) {
    drawerBtn.addEventListener("click", function () {
      var open = drawer.classList.toggle("open");
      drawerBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    drawer.addEventListener("click", function (e) { if (e.target.tagName === "A") drawer.classList.remove("open"); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") drawer.classList.remove("open"); });
  }

  /* ---------- reveal on scroll ---------- */
  var io = null;
  if ("IntersectionObserver" in window) {
    io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
  }
  function observeReveals(scope) {
    var els = $$(".reveal:not(.in)", scope || document);
    els.forEach(function (el) { if (io) io.observe(el); else el.classList.add("in"); });
  }
  observeReveals();
  window.qmt = window.qmt || {};
  window.qmt.reveal = observeReveals;

  /* ---------- reading progress ---------- */
  var bar = $("[data-progress]");
  if (bar) {
    var upd = function () {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.width = (h > 0 ? Math.min(100, (window.scrollY / h) * 100) : 0) + "%";
    };
    upd();
    window.addEventListener("scroll", upd, { passive: true });
    window.addEventListener("resize", upd);
  }

  /* ---------- card spotlight ---------- */
  document.addEventListener("pointermove", function (e) {
    var card = e.target.closest(".card");
    if (!card) return;
    var r = card.getBoundingClientRect();
    card.style.setProperty("--mx", ((e.clientX - r.left) / r.width) * 100 + "%");
    card.style.setProperty("--my", ((e.clientY - r.top) / r.height) * 100 + "%");
  }, { passive: true });

  /* ---------- toasts ---------- */
  var host = $("[data-toasts]");
  function toast(msg, type, ms) {
    if (!host) { host = document.createElement("div"); host.className = "toasts"; host.setAttribute("data-toasts", ""); document.body.appendChild(host); }
    var el = document.createElement("div");
    el.className = "toast " + (type || "ok");
    el.setAttribute("role", "status");
    var icon = type === "err"
      ? '<svg class="ti" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/></svg>'
      : '<svg class="ti" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 6 9 17l-5-5"/></svg>';
    el.innerHTML = icon + "<div></div>";
    el.lastChild.textContent = msg;
    host.appendChild(el);
    setTimeout(function () { el.classList.add("out"); setTimeout(function () { el.remove(); }, 260); }, ms || 3600);
  }
  window.qmt = window.qmt || {};
  window.qmt.toast = toast;
  window.qmt.base = BASE;
  window.qmt.$ = $; window.qmt.$$ = $$;

  /* ---------- store (favorites / compare) ---------- */
  function read(key, def) {
    try { var v = JSON.parse(localStorage.getItem(key)); return Array.isArray(v) ? v : def; } catch (e) { return def; }
  }
  function write(key, val) { try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) {} }
  var store = {
    fav: function () { return read("qmt-fav", []); },
    isFav: function (id) { return store.fav().indexOf(id) > -1; },
    toggleFav: function (id) {
      var f = store.fav(), i = f.indexOf(id);
      if (i > -1) f.splice(i, 1); else f.push(id);
      write("qmt-fav", f); syncCounts(); return i === -1;
    },
    cmp: function () { return read("qmt-cmp", []); },
    inCmp: function (id) { return store.cmp().indexOf(id) > -1; },
    toggleCmp: function (id) {
      var c = store.cmp(), i = c.indexOf(id);
      if (i > -1) c.splice(i, 1);
      else { if (c.length >= 4) { toast("المقارنة بتقبل ٤ منتجات كحد أقصى — شيل واحد الأول", "err"); return null; } c.push(id); }
      write("qmt-cmp", c); syncCounts(); return i === -1;
    },
    clearCmp: function () { write("qmt-cmp", []); syncCounts(); }
  };
  window.qmt.store = store;
  function syncCounts() {
    var f = store.fav().length, c = store.cmp().length;
    $$("[data-fav-count]").forEach(function (el) { el.textContent = f; el.classList.toggle("hidden", f === 0); });
    $$("[data-cmp-count]").forEach(function (el) { el.textContent = c; el.classList.toggle("hidden", c === 0); });
    var cb = $("[data-compare-bar]");
    if (cb) cb.classList.toggle("show", c > 0);
    document.dispatchEvent(new CustomEvent("qmt:store"));
  }
  syncCounts();
  document.addEventListener("click", function (e) {
    var f = e.target.closest("[data-fav]");
    if (f) {
      e.preventDefault();
      var id = f.getAttribute("data-fav");
      var added = store.toggleFav(id);
      f.setAttribute("aria-pressed", added ? "true" : "false");
      f.classList.toggle("is-on", added);
      toast(added ? "اتضاف للمفضلة" : "اتشال من المفضلة", "ok");
      return;
    }
    var c = e.target.closest("[data-cmp]");
    if (c) {
      e.preventDefault();
      var cid = c.getAttribute("data-cmp");
      var res = store.toggleCmp(cid);
      if (res === null) return;
      c.setAttribute("aria-pressed", res ? "true" : "false");
      c.classList.toggle("is-on", res);
      toast(res ? "اتضاف للمقارنة" : "اتشال من المقارنة", "ok");
    }
  });
})();
