/* قبل ما تشتري — Lab tools. Pure client-side math: nothing leaves the page, nothing is stored. */
(function () {
  "use strict";
  function $(s, c) { return (c || document).querySelector(s); }
  function esc(v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]; }); }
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

  /* ---------- long-run running cost ---------- */
  var rc = $("[data-tool=running]");
  if (rc) {
    var rout = $("[data-out]", rc), rmsg = $("[data-share-msg]", rc);
    function val(k) { return num(($("[data-" + k + "]", rc) || {}).value); }
    function side(p) {
      var w = val(p + "-w"), h = val(p + "-h"), m = val(p + "-m");
      var days = val("days"), years = val("years"), price = val("price");
      if (!(w > 0) || !(h >= 0)) return null;
      var monthly = (w / 1000) * h * (days > 0 ? days : 30);
      var yearly = monthly * 12;
      var costYear = price > 0 ? yearly * price : null;
      var maint = m > 0 ? m : 0;
      var total = (costYear != null ? costYear * years : 0) + maint * years;
      return { kwhYear: yearly, costYear: costYear, maint: maint, total: total, years: years,
               name: (($("[data-" + p + "-name]", rc) || {}).value || (p === "a" ? "الجهاز الأول" : "الجهاز التاني")) };
    }
    function renderRc() {
      var A = side("a"), B = side("b");
      if (!A || !B) { rout.innerHTML = '<span class="muted">اكتب قدرة وساعات الجهازين عشان تطلع المقارنة.</span>'; return; }
      var years = A.years || 5;
      var yearsAr = String(years).replace(/[0-9]/g, function (d) { return "٠١٢٣٤٥٦٧٨٩"[d]; });
      var html = '<div class="lab-out">' +
        '<div><span class="lab-k">' + esc(A.name) + ' — استهلاك سنوي</span><b>' + fmt(A.kwhYear, 0) + ' ك.و.س</b></div>' +
        '<div><span class="lab-k">' + esc(B.name) + ' — استهلاك سنوي</span><b>' + fmt(B.kwhYear, 0) + ' ك.و.س</b></div>';
      if (A.costYear != null && B.costYear != null) {
        html += '<div><span class="lab-k">كهرباء ' + yearsAr + ' سنين — ' + esc(A.name) + '</span><b>' + fmt(A.costYear * years, 0) + ' جنيه</b></div>' +
                '<div><span class="lab-k">كهرباء ' + yearsAr + ' سنين — ' + esc(B.name) + '</span><b>' + fmt(B.costYear * years, 0) + ' جنيه</b></div>' +
                '<div><span class="lab-k">الإجمالي مع الصيانة — ' + esc(A.name) + '</span><b>' + fmt(A.total, 0) + ' جنيه</b></div>' +
                '<div><span class="lab-k">الإجمالي مع الصيانة — ' + esc(B.name) + '</span><b>' + fmt(B.total, 0) + ' جنيه</b></div>';
        var diff = A.total - B.total;
        html += '<div><span class="lab-k">الفرق</span><b>' + (diff === 0 ? "متساوي" : fmt(Math.abs(diff), 0) + " جنيه لصالح " + esc(diff > 0 ? B.name : A.name)) + '</b></div>';
      } else {
        html += '<p class="hint">اكتب سعر الكيلوواط من فاتورتك عشان تطلع التكلفة بالجنيه — إحنا مش بنفترض سعر.</p>';
      }
      html += "</div>";
      rout.innerHTML = html;
    }
    rc.addEventListener("input", renderRc);
    rc.addEventListener("change", renderRc);
    var rshare = $("[data-share]", rc);
    if (rshare) rshare.addEventListener("click", function () {
      var q = new URLSearchParams();
      ["price", "days", "years", "a-w", "a-h", "a-m", "b-w", "b-h", "b-m"].forEach(function (k) {
        var v = val(k); if (isFinite(v)) q.set(k, v);
      });
      ["a-name", "b-name"].forEach(function (k) {
        var f = $("[data-" + k + "]", rc); if (f && f.value) q.set(k, f.value);
      });
      var url = location.origin + location.pathname + "?" + q.toString();
      var done = function () { rmsg.textContent = "اتنسخ الرابط — شاركه مع أي حد."; rmsg.className = "form-msg show ok"; };
      if (navigator.share) { navigator.share({ title: "تكلفة التشغيل", url: url }).then(done).catch(function () {}); }
      else if (navigator.clipboard) { navigator.clipboard.writeText(url).then(done).catch(function () { rmsg.textContent = url; }); }
      else { rmsg.textContent = url; }
      if (window.qmtTrack) window.qmtTrack("tool", { tool: "running-cost" });
    });
    (function fromUrl() {
      var q = new URLSearchParams(location.search);
      ["price", "days", "years", "a-w", "a-h", "a-m", "b-w", "b-h", "b-m", "a-name", "b-name"].forEach(function (k) {
        var f = $("[data-" + k + "]", rc); if (f && q.get(k)) f.value = q.get(k);
      });
    })();
    renderRc();
  }

  /* ---------- unit price comparison ---------- */
  var un = $("[data-tool=unit]");
  if (un) {
    var uout = $("[data-out]", un), umsg = $("[data-share-msg]", un);
    function uRead() {
      var g = function (k) { var f = $("[data-" + k + "]", un); return f ? f.value : ""; };
      return {
        unit: ($("[data-unit]", un) || {}).value || "كجم",
        aName: g("a-name") || "الاختيار الأول", bName: g("b-name") || "الاختيار التاني",
        aPrice: num(g("a-price")), aQty: num(g("a-qty")),
        bPrice: num(g("b-price")), bQty: num(g("b-qty"))
      };
    }
    function uCalc(v) {
      if (!(v.aPrice > 0) || !(v.aQty > 0) || !(v.bPrice > 0) || !(v.bQty > 0)) return null;
      var ua = v.aPrice / v.aQty, ub = v.bPrice / v.bQty;
      var cheap = ua < ub ? "a" : (ub < ua ? "b" : "same");
      var hi = Math.max(ua, ub), diff = hi > 0 ? (Math.abs(ua - ub) / hi) * 100 : 0;
      return { ua: ua, ub: ub, cheap: cheap, diff: diff };
    }
    function uRender() {
      var v = uRead(), r = uCalc(v);
      if (!r) { uout.innerHTML = '<span class="muted">اكتب السعر والكمية للاختيارين عشان تطلع المقارنة.</span>'; return; }
      var html = '<div class="lab-out">' +
        '<div><span class="lab-k">' + esc(v.aName) + ' — سعر ال' + esc(v.unit) + '</span><b>' + fmt(r.ua, 2) + ' جنيه</b></div>' +
        '<div><span class="lab-k">' + esc(v.bName) + ' — سعر ال' + esc(v.unit) + '</span><b>' + fmt(r.ub, 2) + ' جنيه</b></div>';
      if (r.cheap === "same") {
        html += '<div><span class="lab-k">النتيجة</span><b>نفس سعر الوحدة بالظبط</b></div>';
      } else {
        var win = r.cheap === "a" ? v.aName : v.bName;
        html += '<div><span class="lab-k">الأوفر لكل ' + esc(v.unit) + '</span><b>' + esc(win) + '</b></div>' +
                '<div><span class="lab-k">فرق السعر في الوحدة</span><b>' + fmt(r.diff, 1) + '%</b></div>';
      }
      html += "</div>";
      html += '<p class="hint">المقارنة بتفترض نفس المنتج ونفس الجودة ونفس الوزن الصافي. الشحن والتوصيل مش محسوبين — ضيفهم على السعر قبل الحساب.</p>';
      uout.innerHTML = html;
    }
    un.addEventListener("input", uRender);
    un.addEventListener("change", uRender);
    var ushare = $("[data-share]", un);
    if (ushare) ushare.addEventListener("click", function () {
      var v = uRead(), q = new URLSearchParams();
      q.set("unit", v.unit);
      if (isFinite(v.aPrice)) q.set("a-price", v.aPrice); if (isFinite(v.aQty)) q.set("a-qty", v.aQty);
      if (isFinite(v.bPrice)) q.set("b-price", v.bPrice); if (isFinite(v.bQty)) q.set("b-qty", v.bQty);
      q.set("a-name", v.aName); q.set("b-name", v.bName);
      var url = location.origin + location.pathname + "?" + q.toString();
      var done = function () { umsg.textContent = "اتنسخ الرابط — شاركه مع أي حد."; umsg.className = "form-msg show ok"; };
      if (navigator.share) { navigator.share({ title: "حاسبة سعر الوحدة", url: url }).then(done).catch(function () {}); }
      else if (navigator.clipboard) { navigator.clipboard.writeText(url).then(done).catch(function () { umsg.textContent = url; }); }
      else { umsg.textContent = url; }
      if (window.qmtTrack) window.qmtTrack("tool", { tool: "unit-price" });
    });
    (function () {
      var q = new URLSearchParams(location.search);
      ["unit", "a-price", "a-qty", "b-price", "b-qty", "a-name", "b-name"].forEach(function (k) {
        var f = $("[data-" + k + "]", un); if (f && q.get(k)) f.value = q.get(k);
      });
    })();
    uRender();
  }

  /* ---------- washer load picker ---------- */
  var wl = $("[data-tool=load]");
  if (wl) {
    var wout = $("[data-out]", wl), wmsg = $("[data-share-msg]", wl);
    function wRead() {
      var g = function (k) { var f = $("[data-" + k + "]", wl); return f ? f.value : ""; };
      return { people: num(g("people")), washes: num(g("washes")), bulky: g("bulky") === "1" };
    }
    function wCalc(v) {
      if (!(v.people > 0) || !(v.washes > 0)) return null;
      var band, why, href, name;
      if (v.bulky || v.people >= 6 || v.washes >= 5) {
        band = "١١–١٣ كجم"; name = "washer-13kg-guide";
        why = [];
        if (v.bulky) why.push("عندك مفارش أو بطانيات كبيرة");
        if (v.people >= 6) why.push("عدد أفراد البيت " + fmt(v.people, 0) + " أو أكتر");
        if (v.washes >= 5) why.push("عدد الغسلات في الأسبوع " + fmt(v.washes, 0) + " أو أكتر");
      } else if (v.people >= 4 || v.washes >= 3) {
        band = "٩–١٠ كجم"; name = "washer-10kg-guide";
        why = [];
        if (v.people >= 4) why.push("عدد أفراد البيت " + fmt(v.people, 0));
        if (v.washes >= 3) why.push("عدد الغسلات في الأسبوع " + fmt(v.washes, 0));
      } else {
        band = "٧–٨ كجم"; name = "washer-8kg-family";
        why = ["عدد أفراد البيت " + fmt(v.people, 0), "عدد الغسلات في الأسبوع " + fmt(v.washes, 0)];
      }
      href = "../" + name + ".html";
      return { band: band, why: why, href: href };
    }
    function wRender() {
      var v = wRead(), r = wCalc(v);
      if (!r) { wout.innerHTML = '<span class="muted">اكتب عدد أفراد البيت وعدد الغسلات في الأسبوع عشان تطلع النتيجة.</span>'; return; }
      var html = '<div class="lab-out"><div><span class="lab-k">الفئة المناسبة</span><b>' + r.band + '</b></div></div>' +
        '<p class="hint">السبب: ' + r.why.join(" · ") + '.</p>' +
        '<p><a class="btn btn--ghost btn--sm" href="' + r.href + '">اقرا دليل الفئة دي</a></p>' +
        '<p class="hint">قاعدة إرشادية مش قاعدة من مصنّع — راجع جدول التغطية في صفحة المصنّع، وقيس مكان الغسالة قبل الشراء.</p>';
      wout.innerHTML = html;
    }
    wl.addEventListener("input", wRender);
    wl.addEventListener("change", wRender);
    var wshare = $("[data-share]", wl);
    if (wshare) wshare.addEventListener("click", function () {
      var v = wRead(), q = new URLSearchParams();
      if (isFinite(v.people)) q.set("people", v.people);
      if (isFinite(v.washes)) q.set("washes", v.washes);
      q.set("bulky", v.bulky ? "1" : "0");
      var url = location.origin + location.pathname + "?" + q.toString();
      var done = function () { wmsg.textContent = "اتنسخ الرابط — شاركه مع أي حد."; wmsg.className = "form-msg show ok"; };
      if (navigator.share) { navigator.share({ title: "أي حمولة غسالة تناسبك؟", url: url }).then(done).catch(function () {}); }
      else if (navigator.clipboard) { navigator.clipboard.writeText(url).then(done).catch(function () { wmsg.textContent = url; }); }
      else { wmsg.textContent = url; }
      if (window.qmtTrack) window.qmtTrack("tool", { tool: "washer-load" });
    });
    (function () {
      var q = new URLSearchParams(location.search);
      ["people", "washes", "bulky"].forEach(function (k) {
        var f = $("[data-" + k + "]", wl); if (f && q.get(k)) f.value = q.get(k);
      });
    })();
    wRender();
  }

})();
