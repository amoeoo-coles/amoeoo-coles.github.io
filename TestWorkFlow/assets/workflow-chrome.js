(function () {
  "use strict";

  var STORAGE_PREFIX = "twSecState:";
  var MENU_STORAGE = "twChromeMenuOpen";

  function pathKey() {
    return location.pathname.replace(/\/index\.html$/i, "").replace(/\/+$/, "") || "/";
  }

  function loadSecState() {
    try {
      var raw = localStorage.getItem(STORAGE_PREFIX + pathKey());
      return raw ? JSON.parse(raw) : {};
    } catch (e) {
      return {};
    }
  }

  function saveSecState(map) {
    try {
      localStorage.setItem(STORAGE_PREFIX + pathKey(), JSON.stringify(map));
    } catch (e) { /* ignore */ }
  }

  function chevronSvg() {
    var s = document.createElement("span");
    s.className = "tw-sec-chev";
    s.setAttribute("aria-hidden", "true");
    return s;
  }

  function secIdFrom(el, idx) {
    if (el.id) return el.id;
    if (el.dataset && el.dataset.secId) return "sec-" + el.dataset.secId;
    return "tw-sec-" + idx;
  }

  function setOpen(card, open, persist) {
    card.classList.toggle("is-open", open);
    var trigger = card.querySelector(".tw-sec-trigger");
    if (trigger) {
      trigger.setAttribute("aria-expanded", open ? "true" : "false");
    }
    if (persist) {
      var map = loadSecState();
      map[secIdFrom(card, 0)] = open;
      saveSecState(map);
    }
  }

  function bindTrigger(card, trigger) {
    function toggle() {
      var open = !card.classList.contains("is-open");
      setOpen(card, open, true);
    }
    trigger.addEventListener("click", toggle);
    trigger.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        toggle();
      }
    });
  }

  function enhanceManualCards() {
    var cards = document.querySelectorAll(".tw-sec-card");
    if (!cards.length) return [];
    var saved = loadSecState();
    cards.forEach(function (card, idx) {
      var id = secIdFrom(card, idx);
      if (!card.id) card.id = id;
      var trigger = card.querySelector(".tw-sec-trigger");
      if (!trigger) return;
      if (!trigger.querySelector(".tw-sec-chev")) {
        trigger.insertBefore(chevronSvg(), trigger.firstChild);
      }
      if (!trigger.hasAttribute("role")) trigger.setAttribute("role", "button");
      if (!trigger.hasAttribute("tabindex")) trigger.setAttribute("tabindex", "0");
      var open = saved[id] !== undefined ? !!saved[id] : true;
      setOpen(card, open, false);
      bindTrigger(card, trigger);
    });
    return cards;
  }

  function autoWrapMainH2() {
    var main = document.querySelector("main[data-tw-sections='auto']");
    if (!main || main.dataset.twSectionsDone) return [];
    var kids = Array.prototype.slice.call(main.children);
    var firstH2 = -1;
    kids.forEach(function (node, i) {
      if (firstH2 < 0 && node.matches && node.matches("h2")) firstH2 = i;
    });
    if (firstH2 < 0) return [];

    var sections = [];
    var i = firstH2;
    while (i < kids.length) {
      var node = kids[i];
      if (!node.matches || !node.matches("h2")) {
        i += 1;
        continue;
      }
      var h2 = node;
      var bodyNodes = [];
      i += 1;
      while (i < kids.length && !(kids[i].matches && kids[i].matches("h2"))) {
        bodyNodes.push(kids[i]);
        i += 1;
      }
      var card = document.createElement("section");
      card.className = "tw-sec-card is-open";
      var trigger = document.createElement("button");
      trigger.type = "button";
      trigger.className = "tw-sec-trigger";
      trigger.appendChild(chevronSvg());
      var title = document.createElement("span");
      title.className = "tw-sec-title";
      title.textContent = h2.textContent;
      trigger.appendChild(title);
      trigger.setAttribute("aria-expanded", "true");
      var body = document.createElement("div");
      body.className = "tw-sec-body";
      if (h2.id) {
        card.id = h2.id;
        trigger.id = h2.id + "-trigger";
      }
      bodyNodes.forEach(function (n) {
        body.appendChild(n);
      });
      card.appendChild(trigger);
      card.appendChild(body);
      main.insertBefore(card, h2);
      h2.remove();
      sections.push(card);
    }
    main.dataset.twSectionsDone = "1";
    return enhanceManualCards();
  }

  function autoWrapStepCards() {
    var main =
      document.querySelector("main[data-tw-sections='step-cards']") ||
      (document.body && document.body.getAttribute("data-tw-sections") === "step-cards"
        ? document.body
        : null);
    if (!main || main.dataset.twSectionsDone) return [];
    var articles = main.querySelectorAll("article.step-card");
    if (!articles.length) return [];
    articles.forEach(function (art, idx) {
      var card = document.createElement("section");
      card.className = "tw-sec-card is-open";
      if (art.id) card.id = art.id;
      var h = art.querySelector("h3");
      var trigger = document.createElement("button");
      trigger.type = "button";
      trigger.className = "tw-sec-trigger";
      trigger.appendChild(chevronSvg());
      var title = document.createElement("span");
      title.className = "tw-sec-title";
      title.textContent = h ? h.textContent : "Step " + (idx + 1);
      trigger.appendChild(title);
      var body = document.createElement("div");
      body.className = "tw-sec-body";
      if (h) h.remove();
      while (art.firstChild) body.appendChild(art.firstChild);
      card.appendChild(trigger);
      card.appendChild(body);
      art.parentNode.replaceChild(card, art);
    });
    main.dataset.twSectionsDone = "1";
    return enhanceManualCards();
  }

  function ensurePageTools(cards) {
    if (!cards.length) return;
    var main = document.querySelector("main");
    if (!main || main.querySelector(".tw-page-tools")) return;
    var h1 = main.querySelector("h1");
    var tools = document.createElement("div");
    tools.className = "tw-page-tools no-print";
    tools.setAttribute("role", "group");
    tools.setAttribute("aria-label", "Section visibility");
    var expand = document.createElement("button");
    expand.type = "button";
    expand.id = "tw-expand-all";
    expand.textContent = "Expand all";
    var collapse = document.createElement("button");
    collapse.type = "button";
    collapse.id = "tw-collapse-all";
    collapse.textContent = "Collapse all";
    tools.appendChild(expand);
    tools.appendChild(collapse);
    if (h1 && h1.nextSibling) main.insertBefore(tools, h1.nextSibling);
    else main.insertBefore(tools, main.firstChild);
    expand.addEventListener("click", function () {
      document.querySelectorAll(".tw-sec-card").forEach(function (c) {
        setOpen(c, true, true);
      });
    });
    collapse.addEventListener("click", function () {
      document.querySelectorAll(".tw-sec-card").forEach(function (c) {
        setOpen(c, false, true);
      });
    });
  }

  function initSections() {
    document.body.classList.add("tw-chrome");
    var cards = enhanceManualCards();
    if (!cards.length) cards = autoWrapMainH2();
    if (!cards.length) cards = autoWrapStepCards();
    ensurePageTools(cards);
  }

  function initCompactMenu() {
    var nav = document.querySelector("nav.site.im");
    if (!nav || nav.dataset.imCompactDone) return;
    nav.dataset.imCompactDone = "1";

    var panel = document.createElement("div");
    panel.className = "im-menu-panel";
    var toMove = [];
    Array.prototype.slice.call(nav.children).forEach(function (ch) {
      if (ch.id === "tt-wrap") return;
      toMove.push(ch);
    });
    toMove.forEach(function (ch) {
      panel.appendChild(ch);
    });

    var btn = document.createElement("button");
    btn.type = "button";
    btn.id = "im-menu-btn";
    btn.setAttribute("aria-label", "Open site menu");
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", "im-menu-panel");
    btn.innerHTML =
      '<span class="im-bars" aria-hidden="true"><span></span><span></span><span></span></span>';
    panel.id = "im-menu-panel";

    var tt = document.getElementById("tt-wrap");
    if (tt && tt.parentNode === nav) {
      nav.insertBefore(btn, tt.nextSibling);
    } else {
      nav.insertBefore(btn, nav.firstChild);
    }
    nav.appendChild(panel);

    function setMenuOpen(open) {
      nav.classList.toggle("im-menu-open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Close site menu" : "Open site menu");
      try {
        localStorage.setItem(MENU_STORAGE, open ? "1" : "0");
      } catch (e) { /* ignore */ }
    }

    btn.addEventListener("click", function () {
      setMenuOpen(!nav.classList.contains("im-menu-open"));
    });

    document.addEventListener("click", function (ev) {
      if (!nav.classList.contains("im-menu-open")) return;
      if (nav.contains(ev.target)) return;
      setMenuOpen(false);
    });

    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && nav.classList.contains("im-menu-open")) setMenuOpen(false);
    });

    var savedMenu = null;
    try {
      savedMenu = localStorage.getItem(MENU_STORAGE);
    } catch (e) { /* ignore */ }
    setMenuOpen(savedMenu === "1");
  }

  function whenImMenuReady(cb) {
    var tries = 0;
    (function tick() {
      var nav = document.querySelector("nav.site.im");
      if (nav && nav.querySelector(".im-main")) {
        cb();
        return;
      }
      if (++tries > 100) return;
      setTimeout(tick, 40);
    })();
  }

  function run() {
    initSections();
    whenImMenuReady(initCompactMenu);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else {
    run();
  }
})();