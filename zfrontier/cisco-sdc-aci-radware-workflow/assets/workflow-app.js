
(function () {
  "use strict";
  var KEY = "sdcAciRadwareWorkflow_v1";
  var steps = window.SDC_STEPS || [];
  var state = { index: 0, done: {} };

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (raw) state = Object.assign(state, JSON.parse(raw));
    } catch (e) {}
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  }
  function stepAt(i) { return steps[i] || null; }

  function renderRail() {
    var rail = document.getElementById("sdc-rail");
    if (!rail) return;
    rail.innerHTML = "";
    var curPh = -1;
    steps.forEach(function (st, i) {
      if (st.phase !== curPh) {
        curPh = st.phase;
        var h = document.createElement("div");
        h.className = "sdc-phase-h";
        h.textContent = "Phase " + curPh;
        rail.appendChild(h);
      }
      var b = document.createElement("button");
      b.type = "button";
      b.className = "sdc-step-btn" + (i === state.index ? " on" : "") + (state.done[st.id] ? " done" : "");
      b.textContent = st.order + ". " + st.title;
      b.onclick = function () { state.index = i; save(); renderAll(); };
      rail.appendChild(b);
    });
  }

  function renderMain() {
    var st = stepAt(state.index);
    if (!st) return;
    var title = document.getElementById("sdc-title");
    var meta = document.getElementById("sdc-meta");
    var chips = document.getElementById("sdc-var-chips");
    var intent = document.getElementById("sdc-intent");
    var pre = document.getElementById("sdc-pre");
    var post = document.getElementById("sdc-post");
    if (title) title.textContent = st.title;
    if (meta) meta.innerHTML = "<span>GUI: <code>" + esc(st.guiPath) + "</code></span> · <span>Phase " + st.phase + "</span>";
    if (chips) {
      chips.innerHTML = st.vars.map(function (v) {
        return "<code>{{ " + esc(v) + " }}</code>";
      }).join("");
    }
    if (intent) intent.textContent = st.intent;
    if (pre) pre.textContent = st.preChecks;
    if (post) post.textContent = st.postChecks;
  }

  function renderAll() {
    renderRail();
    renderMain();
  }

  function wireNav() {
    var prev = document.getElementById("sdc-prev");
    var next = document.getElementById("sdc-next");
    var done = document.getElementById("sdc-mark-done");
    if (prev) prev.onclick = function () {
      state.index = Math.max(0, state.index - 1);
      save(); renderAll();
    };
    if (next) next.onclick = function () {
      state.index = Math.min(steps.length - 1, state.index + 1);
      save(); renderAll();
    };
    if (done) done.onclick = function () {
      var st = stepAt(state.index);
      if (st) state.done[st.id] = true;
      state.index = Math.min(steps.length - 1, state.index + 1);
      save(); renderAll();
    };
  }

  load();
  renderAll();
  wireNav();
})();
