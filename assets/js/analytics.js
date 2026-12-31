/* قبل ما تشتري — privacy-first analytics.
   No cookies, no IP, no personal data: a random per-tab id in sessionStorage and aggregate counters.
   Writes go to Supabase; only admins can read them. */
(function () {
  "use strict";
  var CFG = window.QMT_SUPABASE || {};
  if (!CFG.url || !CFG.anonKey) return;
  // never record local files, previews or non-public protocols
  if (!/^https?:$/.test(location.protocol)) return;
  if (!/^\/qabl-ma-teshtry\//.test(location.pathname) && location.pathname !== "/qabl-ma-teshtry/") return;
  var KEY = "qmt-sid";

  function sid() {
    try {
      var v = sessionStorage.getItem(KEY);
      if (!v) {
        v = Math.random().toString(36).slice(2) + Date.now().toString(36);
        sessionStorage.setItem(KEY, v);
      }
      return v;
    } catch (e) { return null; }
  }

  function refHost() {
    try {
      if (!document.referrer) return null;
      var h = new URL(document.referrer).hostname;
      return h === location.hostname ? null : h.slice(0, 80);
    } catch (e) { return null; }
  }

  function send(kind, extra) {
    var body = { kind: kind, path: (location.pathname + "").slice(0, 200), ref_host: refHost(), meta: {} };
    var s = sid();
    if (s) body.meta.sid = s;
    if (extra) for (var k in extra) { if (k === "meta") { for (var m in extra.meta) body.meta[m] = extra.meta[m]; } else body[k] = extra[k]; }
    try {
      fetch(CFG.url.replace(/\/$/, "") + "/rest/v1/events", {
        method: "POST",
        keepalive: true,
        headers: { "Content-Type": "application/json", apikey: CFG.anonKey, Authorization: "Bearer " + CFG.anonKey, Prefer: "return=minimal" },
        body: JSON.stringify(body)
      }).catch(function () {});
    } catch (e) {}
  }

  // one view per page load
  send("view", null);

  // public hook for tools, product links and share buttons
  window.qmtTrack = function (kind, extra) {
    var allowed = { search: 1, tool: 1, product_click: 1, share: 1, guide_read: 1 };
    if (!allowed[kind]) return;
    send(kind, extra || null);
  };

  // search tracking: the header search and the search page both fire on submit
  document.addEventListener("submit", function (ev) {
    var f = ev.target.closest ? ev.target.closest("[data-search]") : null;
    if (!f) return;
    var q = (f.querySelector("input[name=q]") || {}).value || "";
    q = q.trim().slice(0, 60);
    if (q) window.qmtTrack("search", { meta: { q: q } });
  }, true);

  // affiliate clicks: which page, which ASIN, which slot — no personal data
  document.addEventListener("click", function (ev) {
    var el = ev.target && ev.target.closest ? ev.target.closest("[data-aff]") : null;
    if (!el) return;
    send("affiliate_click", { asin: (el.getAttribute("data-aff") || "").slice(0, 20),
                              slot: (el.getAttribute("data-aff-slot") || "").slice(0, 20),
                              page: (el.getAttribute("data-aff-page") || "").slice(0, 120),
                              meta: {} });
  }, true);
})();
