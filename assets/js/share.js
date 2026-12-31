/* share + copy-link */
(function () {
  "use strict";
  var base = document.documentElement.getAttribute("data-base") || "";
  function toast(m, t) { if (window.qmt && window.qmt.toast) window.qmt.toast(m, t); }
  function copy(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (res, rej) {
      var ta = document.createElement("textarea");
      ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); res(); } catch (e) { rej(e); }
      document.body.removeChild(ta);
    });
  }
  document.addEventListener("click", function (e) {
    var s = e.target.closest("[data-share]");
    if (s) {
      e.preventDefault();
      var data = { title: document.title, url: location.href };
      if (navigator.share) { navigator.share(data).catch(function () {}); }
      else { copy(location.href).then(function () { toast("اتنسخ رابط الصفحة"); }).catch(function () { toast("مش قادر أنسخ الرابط", "err"); }); }
      return;
    }
    var c = e.target.closest("[data-copy]");
    if (c) {
      e.preventDefault();
      copy(c.getAttribute("data-copy") || location.href)
        .then(function () { toast("اتنسخ الرابط"); })
        .catch(function () { toast("مش قادر أنسخ الرابط", "err"); });
    }
  });
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-share-compare]");
    if (!b) return;
    var msg = document.querySelector("[data-share-msg]");
    var url = location.origin + location.pathname;
    var done = function () { if (msg) { msg.textContent = "اتنسخ الرابط — شاركه مع أي حد."; msg.className = "form-msg show ok"; } if (window.qmtTrack) window.qmtTrack("share", { meta: { what: "compare" } }); };
    if (navigator.share) { navigator.share({ title: document.title, url: url }).then(done).catch(function () {}); return; }
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(done).catch(function () { if (msg) msg.textContent = url; });
    else if (msg) msg.textContent = url;
  });
})();
