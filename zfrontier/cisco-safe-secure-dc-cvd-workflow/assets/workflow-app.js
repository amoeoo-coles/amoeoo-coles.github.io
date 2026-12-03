(function () {
  "use strict";
  var STORAGE_KEY = "safeSecureDcCvd_v1";
  var steps = window.SDC_STEPS || [];
  var phases = window.SDC_PHASES || [];
  var master = null;
  var state = { index: 0, done: {} };

  function esc(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function loadState() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (raw) state = Object.assign(state, JSON.parse(raw));
    } catch (e) { /* ignore */ }
  }
  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) { /* ignore */ }
  }

  function getByPath(obj, path) {
    if (!obj || !path) return undefined;
    var parts = path.split(".");
    var cur = obj;
    for (var i = 0; i < parts.length; i++) {
      if (cur == null) return undefined;
      var key = parts[i];
      if (/^\d+$/.test(key) && Array.isArray(cur)) cur = cur[parseInt(key, 10)];
      else cur = cur[key];
    }
    return cur;
  }

  function resolveVar(path) {
    var v = getByPath(master, path);
    if (v === undefined || v === null) return "(unset)";
    if (typeof v === "object") return JSON.stringify(v);
    return String(v);
  }

  function renderRail() {
    var rail = document.getElementById("sdc-rail");
    if (!rail) return;
    var html = "";
    var lastPhase = -1;
    steps.forEach(function (step, idx) {
      if (step.phase !== lastPhase) {
        lastPhase = step.phase;
        var ph = phases.find(function (p) { return p.id === step.phase; });
        html += '<div class="tw-track-h">' + esc(ph ? ph.title.split("—")[0].trim() : "Phase " + step.phase) + "</div>";
      }
      var cls = "tw-step-btn" + (idx === state.index ? " on" : "") + (state.done[step.id] ? " done" : "");
      html +=
        '<button type="button" class="' +
        cls +
        '" data-idx="' +
        idx +
        '"><span class="ord">' +
        step.order +
        ".</span> " +
        esc(step.title) +
        "</button>";
    });
    rail.innerHTML = html;
    rail.querySelectorAll("button[data-idx]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.index = parseInt(btn.getAttribute("data-idx"), 10);
        saveState();
        renderStep();
        renderRail();
      });
    });
  }

  function renderStep() {
    var step = steps[state.index];
    if (!step) return;
    var main = document.getElementById("sdc-main");
    if (!main) return;
    var varHtml = (step.vars || [])
      .map(function (v) {
        return (
          '<button type="button" class="sdc-var" data-var="' +
          esc(v) +
          '" title="Copy {{ ' +
          esc(v) +
          ' }}">{{ ' +
          esc(v) +
          " }}</button>"
        );
      })
      .join("");
    var verifyLi = (step.verify || []).map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("");
    main.innerHTML =
      '<div class="tw-progress">Step ' +
      (state.index + 1) +
      " of " +
      steps.length +
      " · " +
      esc(step.phaseTitle) +
      '</div><h2 style="margin:0 0 8px;font-size:1.25rem">' +
      esc(step.title) +
      '</h2><div class="tw-meta"><span><strong>APIC / GUI:</strong> ' +
      esc(step.guiPath) +
      "</span><span><strong>NDO:</strong> " +
      esc(step.ndoPath) +
      '</span></div><h3 style="font-size:1rem;margin:12px 0 6px">Master variable bindings</h3><div class="sdc-vars">' +
      varHtml +
      '</div><div class="sdc-block"><h4>Security policy intent</h4><p style="margin:0;font-size:13.5px">' +
      esc(step.intent) +
      '</p></div><div class="sdc-block"><h4>Verification checks</h4><ul>' +
      verifyLi +
      '</ul></div><div class="tw-nav-row"><button type="button" id="sdc-prev">← Previous</button><button type="button" class="tw-toolbar btn-mark" id="sdc-done">Mark done</button><button type="button" id="sdc-next">Next →</button></div>';
    main.querySelectorAll(".sdc-var").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var path = btn.getAttribute("data-var");
        var text = "{{ " + path + " }} = " + resolveVar(path);
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text);
        }
      });
    });
    var prev = document.getElementById("sdc-prev");
    var next = document.getElementById("sdc-next");
    var done = document.getElementById("sdc-done");
    if (prev)
      prev.onclick = function () {
        state.index = Math.max(0, state.index - 1);
        saveState();
        renderStep();
        renderRail();
      };
    if (next)
      next.onclick = function () {
        state.index = Math.min(steps.length - 1, state.index + 1);
        saveState();
        renderStep();
        renderRail();
      };
    if (done)
      done.onclick = function () {
        state.done[step.id] = true;
        saveState();
        renderRail();
      };
    var hashPhase = "phase-" + step.phase;
    if (location.hash !== "#" + hashPhase) history.replaceState(null, "", "#" + hashPhase);
  }

  function initMasterPanel(data) {
    master = data;
    var tree = document.getElementById("mv-tree");
    var search = document.getElementById("mv-search");
    if (!tree) return;
    function renderTree() {
      var q = (search && search.value || "").toLowerCase();
      var text = JSON.stringify(data, null, 2);
      if (q) {
        var lines = text.split("\n").filter(function (ln) { return ln.toLowerCase().indexOf(q) >= 0; });
        tree.textContent = lines.length ? lines.join("\n") : "(no matches)";
      } else tree.textContent = text;
    }
    renderTree();
    if (search) search.addEventListener("input", renderTree);
    var copyYaml = document.getElementById("mv-copy-yaml");
    var copyJson = document.getElementById("mv-copy-json");
    var dlYaml = document.getElementById("mv-dl-yaml");
    var dlJson = document.getElementById("mv-dl-json");
    if (copyJson)
      copyJson.onclick = function () {
        navigator.clipboard.writeText(JSON.stringify(data, null, 2));
      };
    if (copyYaml && window.SDC_YAML_TEXT)
      copyYaml.onclick = function () {
        navigator.clipboard.writeText(window.SDC_YAML_TEXT);
      };
    if (dlJson) dlJson.href = "master-vars.json";
    if (dlYaml) dlYaml.href = "master-vars.yaml";
  }

  function bootFromHash() {
    var h = (location.hash || "").replace(/^#/, "");
    if (h.indexOf("phase-") === 0) {
      var p = parseInt(h.split("-")[1], 10);
      var idx = steps.findIndex(function (s) { return s.phase === p; });
      if (idx >= 0) state.index = idx;
    }
    if (h === "workflow" && document.getElementById("sdc-main")) {
      document.getElementById("workflow-section").scrollIntoView({ behavior: "smooth" });
    }
  }

  function init() {
    loadState();
    bootFromHash();
    fetch("master-vars.json")
      .then(function (r) { return r.json(); })
      .then(function (data) {
        initMasterPanel(data);
        renderRail();
        renderStep();
      })
      .catch(function () {
        renderRail();
        renderStep();
      });
    fetch("master-vars.yaml")
      .then(function (r) { return r.text(); })
      .then(function (t) { window.SDC_YAML_TEXT = t; })
      .catch(function () {});
    window.addEventListener("hashchange", bootFromHash);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();