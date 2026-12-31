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

  /* ---------- air conditioner sizing ---------- */
  var ac = $("[data-tool=ac]");
  if (ac) {
    var aout = $("[data-out]", ac), amsg = $("[data-share-msg]", ac);
    var CLASSES = [
      { btu: 10000, hp: "١.٢٥", label: "١٠٬٠٠٠ BTU (١.٢٥ حصان)" },
      { btu: 12000, hp: "١.٥", label: "١٢٬٠٠٠ BTU (١.٥ حصان)" },
      { btu: 16000, hp: "٢", label: "١٦٬٠٠٠ BTU (٢ حصان)" },
      { btu: 20000, hp: "٢.٥", label: "٢٠٬٠٠٠ BTU (٢.٥ حصان)" },
      { btu: 24000, hp: "٣", label: "٢٤٬٠٠٠ BTU (٣ حصان)" },
      { btu: 32000, hp: "٤", label: "٣٢٬٠٠٠ BTU (٤ حصان)" },
      { btu: 40000, hp: "٥", label: "٤٠٬٠٠٠ BTU (٥ حصان)" },
      { btu: 48000, hp: "٦", label: "٤٨٬٠٠٠ BTU (٦ حصان)" }
    ];
    function readAc() {
      return {
        area: num($("[data-area]", ac).value),
        height: num($("[data-height]", ac).value) || 2.7,
        sun: num($("[data-sun]", ac).value) || 0,
        floor: num($("[data-floor]", ac).value) || 0,
        people: num($("[data-people]", ac).value) || 1,
        room: num($("[data-room]", ac).value) || 0
      };
    }
    function calcAc(v) {
      if (!(v.area >= 4)) return null;
      var base = v.area * 1000;                       // CPA table: ~10,000 BTU per 10 m²
      var sunF = [0, 0.10, 0.20][v.sun] || 0;          // our estimate
      var floorF = v.floor ? 0.10 : 0;
      var peopleF = Math.max(0, v.people - 2) * 0.03;
      var heightF = Math.max(0, (v.height - 2.7) / 2.7) * 0.10;
      var extra = sunF + floorF + peopleF + heightF + v.room;
      var high = base * (1 + extra);
      var cls = CLASSES.filter(function (c) { return c.btu >= high; })[0] || null;
      return { base: base, high: high, extra: extra, cls: cls, overflow: !cls };
    }
    function renderAc() {
      var v = readAc(), r = calcAc(v);
      if (!r) { aout.innerHTML = '<span class="muted">اكتب مساحة المكان (٤ متر مربع على الأقل) عشان تطلع النتيجة.</span>'; return; }
      var pct = Math.round(r.extra * 100);
      aout.innerHTML = '<div class="lab-out">' +
        '<div><span class="lab-k">الأساس من المساحة</span><b>' + fmt(r.base, 0) + ' BTU</b></div>' +
        '<div><span class="lab-k">بعد ظروف المكان (+' + pct + '٪)</span><b>' + fmt(r.high, 0) + ' BTU</b></div>' +
        '<div><span class="lab-k">أقرب سعة قياسية تشتريها</span><b>' +
          (r.overflow ? "أكبر من ٤٨ ألف BTU — محتاج أكتر من وحدة أو استشارة فني" : r.cls.label) + '</b></div>' +
        "</div>" +
        '<p class="hint">لو المكان بتتعرض لشمس قوية جدًا أو فيه زجاج كبير، خُد السعة الأعلى. ولو النتيجة على الحد بالظبط، الأفضل تتأكد مع فني تركيب قبل الشراء.</p>';
    }
    function fromUrlAc() {
      var q = new URLSearchParams(location.search);
      ["area", "height", "sun", "floor", "people", "room"].forEach(function (k) {
        var f = $("[data-" + k + "]", ac);
        if (f && q.get(k)) f.value = q.get(k);
      });
    }
    ac.addEventListener("input", renderAc);
    ac.addEventListener("change", renderAc);
    var ashare = $("[data-share]", ac);
    if (ashare) ashare.addEventListener("click", function () {
      var v = readAc(), q = new URLSearchParams();
      ["area", "height", "sun", "floor", "people", "room"].forEach(function (k) { if (isFinite(v[k])) q.set(k, v[k]); });
      var url = location.origin + location.pathname + "?" + q.toString();
      var done = function () { amsg.textContent = "اتنسخ الرابط — شاركه مع أي حد."; amsg.className = "form-msg show ok"; };
      if (navigator.share) { navigator.share({ title: "حاسبة قدرة التكييف", url: url }).then(done).catch(function () {}); }
      else if (navigator.clipboard) { navigator.clipboard.writeText(url).then(done).catch(function () { amsg.textContent = url; }); }
      else { amsg.textContent = url; }
      if (window.qmtTrack) window.qmtTrack("tool", { tool: "ac" });
    });
    fromUrlAc(); renderAc();
  }

})();
