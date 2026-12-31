/* قبل ما تشتري — Lab tools. Pure client-side math: nothing leaves the page, nothing is stored. */
(function () {
  "use strict";
  function $(s, c) { return (c || document).querySelector(s); }
  function num(v) { var n = parseFloat(String(v).replace(/[^\d.,-]/g, "").replace(",", ".")); return isFinite(n) ? n : NaN; }
  function fmt(n, d) { return (Math.round(n * Math.pow(10, d || 0)) / Math.pow(10, d || 0)).toLocaleString("ar-EG", { maximumFractionDigits: d || 0 }); }

  /* ---------- electricity consumption ---------- */
  var el = $("[data-tool=electricity]");
  if (el) {
    var out = $("[data-out]", el), shareMsg = $("[data-share-msg]", el);
    function read() {
      var w = num($("[data-w]", el).value);
      var h = num($("[data-h]", el).value);
      var d = num($("[data-d]", el).value);
      var price = num($("[data-price]", el).value);
      var label = ($("[data-label]", el) || {}).value || "الجهاز";
      return { w: w, h: h, d: d, price: price, label: label };
    }
    function calc(v) {
      if (!(v.w > 0) || !(v.h >= 0) || !(v.d > 0)) return null;
      var daily = (v.w / 1000) * v.h;
      var monthly = daily * v.d;
      var yearly = monthly * 12;
      return { daily: daily, monthly: monthly, yearly: yearly, cost: isFinite(v.price) && v.price > 0 ? monthly * v.price : null,
               costYear: isFinite(v.price) && v.price > 0 ? yearly * v.price : null };
    }
    function render() {
      var v = read(), r = calc(v);
      if (!r) { out.innerHTML = '<span class="muted">اكتب القدرة بالواط وعدد الساعات والمدة بالأيام عشان تطلع النتيجة.</span>'; return; }
      var html = '<div class="lab-out">' +
        '<div><span class="lab-k">الاستهلاك اليومي</span><b>' + fmt(r.daily, 2) + ' ك.و.س</b></div>' +
        '<div><span class="lab-k">الاستهلاك الشهري</span><b>' + fmt(r.monthly, 1) + ' ك.و.س</b></div>' +
        '<div><span class="lab-k">الاستهلاك السنوي</span><b>' + fmt(r.yearly, 0) + ' ك.و.س</b></div>';
      if (r.cost != null) {
        html += '<div><span class="lab-k">التكلفة الشهرية التقديرية</span><b>' + fmt(r.cost, 0) + ' جنيه</b></div>' +
                '<div><span class="lab-k">التكلفة السنوية التقديرية</span><b>' + fmt(r.costYear, 0) + ' جنيه</b></div>';
      }
      html += "</div>";
      if (r.cost == null) html += '<p class="hint">لو كتبت سعر الكيلوواط من فاتورتك، هنحسب التكلفة كمان — إحنا مش بنفترض سعر من عندنا.</p>';
      out.innerHTML = html;
    }
    function fromUrl() {
      var q = new URLSearchParams(location.search);
      ["w", "h", "d", "price", "label"].forEach(function (k) {
        var f = $("[data-" + k + "]", el);
        if (f && q.get(k)) f.value = q.get(k);
      });
    }
    el.addEventListener("input", render);
    var share = $("[data-share]", el);
    if (share) share.addEventListener("click", function () {
      var v = read();
      var q = new URLSearchParams();
      ["w", "h", "d", "price"].forEach(function (k) { if (isFinite(v[k])) q.set(k, v[k]); });
      if (v.label) q.set("label", v.label);
      var url = location.origin + location.pathname + "?" + q.toString();
      var done = function () { shareMsg.textContent = "اتنسخ الرابط — شاركه مع أي حد."; shareMsg.className = "form-msg show ok"; if (window.qmtTrack) window.qmtTrack("share", { meta: { what: "electricity" } }); };
      if (navigator.share) { navigator.share({ title: "حاسبة استهلاك الكهرباء", url: url }).then(done).catch(function () {}); return; }
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done).catch(function () { shareMsg.textContent = url; });
      else { shareMsg.textContent = url; }
      if (window.qmtTrack) window.qmtTrack("tool", { tool: "electricity" });
    });
    fromUrl(); render();
  }
})();
