(function () {
  var data = window.PATTHANA_DATA || [];
  var labels = window.PATTHANA_FILTERS || {};

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function buildGrid() {
    var grid = document.getElementById("paccaya-grid");
    if (!grid) return;
    data.forEach(function (p) {
      var a = el("a", "grid-cell");
      a.href = "#" + p.id;
      a.dataset.filters = p.filters.join(" ");
      a.innerHTML =
        '<span class="gc-n">' +
        p.n +
        "</span>" +
        '<span class="gc-pali">' +
        p.pali +
        "</span>" +
        '<span class="gc-my">' +
        p.my +
        "</span>";
      grid.appendChild(a);
    });
  }

  function buildSections() {
    var mount = document.getElementById("paccaya-sections");
    if (!mount) return;
    data.forEach(function (p) {
      var sec = el("section", "paccaya-row card");
      sec.id = p.id;
      var left = el("div", "p-left");
      var slideNum = (p.slide || "").replace(/\D/g, "");
      left.innerHTML =
        '<h2><span class="num">' +
        p.n +
        "</span> " +
        p.pali +
        " · " +
        p.my +
        "</h2>" +
        '<figure class="slide-fig"><img src="/zfrontier/patthana-24-paccaya/assets/' +
        p.slide +
        '" alt="Slide ' +
        slideNum +
        ": " +
        p.pali +
        ' Paccaya" loading="lazy" width="800" height="600"><figcaption>ပညာသုမ္မဒါန · Slide ' +
        slideNum +
        "</figcaption></figure>" +
        '<div class="pali-block">' +
        '<p class="pali-mm mm">' +
        p.paliMm +
        "</p>" +
        '<p class="pali-ro ro">' +
        p.paliRo +
        "</p>" +
        "</div>";

      var chips = p.filters
        .map(function (f) {
          return (
            '<span class="tag" data-f="' +
            f +
            '">' +
            (labels[f] || f) +
            "</span>"
          );
        })
        .join("");
      var right = el("div", "p-right");
      right.innerHTML =
        '<p class="fill-label">Missing pieces filled in</p>' +
        "<dl class='fill-dl'>" +
        "<dt>English</dt><dd>" +
        p.en +
        "</dd>" +
        "<dt>မြန်မာ အဓိပ္ပာယ်</dt><dd class='mm'>" +
        p.my +
        " ပစ္စယ</dd>" +
        "<dt>ပစ္စယတရား → ပစ္စယုပ္ပန်တရား</dt><dd><span class='mm'>" +
        p.paccayaDhamma +
        "</span> → <span class='mm'>" +
        p.paccayuppannaDhamma +
        "</span></dd>" +
        "<dt>Paṭṭhāna cluster / timing</dt><dd>" +
        p.cluster +
        " <span class='muted'>(" +
        p.timing.join(", ") +
        ")</span></dd>" +
        "<dt>Everyday example</dt><dd>" +
        p.example +
        "</dd>" +
        "<dt>Meditation / study</dt><dd>" +
        p.meditation +
        "</dd>" +
        (p.note ? "<dt>Note</dt><dd>" + p.note + "</dd>" : "") +
        "</dl>" +
        '<div class="chip-row">' +
        chips +
        "</div>";

      sec.appendChild(left);
      sec.appendChild(right);
      mount.appendChild(sec);
    });
  }

  function setupFilters() {
    var bar = document.getElementById("filter-bar");
    var cells = document.querySelectorAll(".grid-cell");
    var rows = document.querySelectorAll(".paccaya-row");
    if (!bar) return;
    bar.addEventListener("click", function (ev) {
      var btn = ev.target.closest("button[data-filter]");
      if (!btn) return;
      bar.querySelectorAll("button").forEach(function (b) {
        b.classList.toggle("on", b === btn);
      });
      var f = btn.dataset.filter;
      function match(el) {
        if (f === "all") return true;
        var fs = (el.dataset.filters || "").split(/\s+/);
        return fs.indexOf(f) >= 0;
      }
      cells.forEach(function (c) {
        c.classList.toggle("hidden", !match(c));
      });
      rows.forEach(function (r) {
        var tags = r.querySelectorAll(".tag");
        var ok = f === "all";
        if (!ok) {
          tags.forEach(function (t) {
            if (t.dataset.f === f) ok = true;
          });
        }
        r.classList.toggle("dimmed", !ok);
      });
    });
  }

  function fillOverviewSlides() {
    var slides = [
      { file: "slide-01.jpg", title: "Uddesa + Hetu", ids: ["p01"] },
      { file: "slide-02.jpg", title: "Ārammaṇa & Adhipati", ids: ["p02", "p03"] },
      { file: "slide-03.jpg", title: "Anantara", ids: ["p04"] },
      { file: "slide-04.jpg", title: "Samanantara", ids: ["p05"] },
      { file: "slide-05.jpg", title: "Sahajāta & Aññamañña", ids: ["p06", "p07"] },
      { file: "slide-06.jpg", title: "Nissaya", ids: ["p08"] },
      { file: "slide-07.jpg", title: "Upanissaya", ids: ["p09"] },
      { file: "slide-08.jpg", title: "Purejāta", ids: ["p10"] },
      {
        file: "slide-09.jpg",
        title: "Pacchājāta · Āsevana · Kamma · Vipāka",
        ids: ["p11", "p12", "p13", "p14"],
      },
      { file: "slide-10.jpg", title: "Āhāra & Indriya", ids: ["p15", "p16"] },
      {
        file: "slide-11.jpg",
        title: "Jhāna · Magga · Sampayutta · Vippayutta",
        ids: ["p17", "p18", "p19", "p20"],
      },
      { file: "slide-12.jpg", title: "Atthi", ids: ["p21"] },
      { file: "slide-13.jpg", title: "Natthi · Vigata · Avigata (1)", ids: ["p22", "p23", "p24"] },
      { file: "slide-14.jpg", title: "Avigata (2) + niṭṭhita", ids: ["p24"] },
    ];
    var nav = document.getElementById("slide-jump");
    if (!nav) return;
    slides.forEach(function (s, i) {
      var a = el("a", "slide-jump-link");
      a.href = "#" + s.ids[0];
      a.textContent = i + 1 + ". " + s.title;
      nav.appendChild(a);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    buildGrid();
    buildSections();
    setupFilters();
    fillOverviewSlides();
  });
})();