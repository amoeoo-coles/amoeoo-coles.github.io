(function () {
  "use strict";
  var LS_KEY = "mpwf-progress";
  var MV_LS = "mpwf-master-vars-yaml";
  var steps = window.MPWF_STEPS || [];
  var flat = window.MPWF_FLAT_VARS || {};
  var idx = 0;

  function el(id) {
    return document.getElementById(id);
  }

  function loadProgress() {
    try {
      return JSON.parse(localStorage.getItem(LS_KEY) || "{}") || {};
    } catch (e) {
      return {};
    }
  }

  function saveProgress(map) {
    try {
      localStorage.setItem(LS_KEY, JSON.stringify(map || {}));
    } catch (e) {}
  }

  function substitute(text) {
    if (!text) return "";
    return String(text).replace(/\{\{\s*([a-zA-Z0-9_.]+)\s*\}\}/g, function (_, key) {
      if (flat[key] != null) return String(flat[key]);
      return "{{" + key + "}}";
    });
  }

  function buildRail() {
    var rail = el("mp-rail");
    if (!rail) return;
    rail.innerHTML = "";
    var prog = loadProgress();
    var lastPhase = -1;
    steps.forEach(function (s, i) {
      if (s.phase !== lastPhase) {
        lastPhase = s.phase;
        var h = document.createElement("div");
        h.className = "mp-phase-h";
        h.textContent = "Phase " + s.phase;
        rail.appendChild(h);
      }
      var b = document.createElement("button");
      b.type = "button";
      b.className =
        "mp-step-btn" +
        (i === idx ? " on" : "") +
        (prog[s.id] ? " done" : "");
      b.innerHTML =
        '<span class="ord">' +
        (i + 1) +
        ".</span> " +
        s.title.replace(/</g, "&lt;");
      b.addEventListener("click", function () {
        idx = i;
        renderStep();
        buildRail();
      });
      rail.appendChild(b);
    });
  }

  function renderStep() {
    var s = steps[idx];
    if (!s) return;
    el("mp-title").textContent = s.phaseTitle + " — " + s.title;
    el("mp-meta").innerHTML =
      "<div><strong>GUI:</strong> " +
      substitute(s.guiPath) +
      "</div><div><strong>MO / API:</strong> <code>" +
      substitute(s.apicClass) +
      "</code></div>";
    var varsHost = el("mp-vars");
    varsHost.innerHTML = (s.vars || [])
      .map(function (v) {
        return "<code>{{<wbr />" + v + "}}</code>";
      })
      .join("");
    el("mp-actions").textContent = substitute(s.actions);
    el("mp-pre").innerHTML = (s.preChecks || [])
      .map(function (c) {
        return "<li>" + substitute(c) + "</li>";
      })
      .join("");
    el("mp-post").innerHTML = (s.postChecks || [])
      .map(function (c) {
        return "<li>" + substitute(c) + "</li>";
      })
      .join("");
    el("mp-rollback").textContent = substitute(s.rollback);
    el("mp-progress-label").textContent =
      "Step " + (idx + 1) + " of " + steps.length;
  }

  function initNav() {
    el("mp-prev").addEventListener("click", function () {
      if (idx > 0) {
        idx--;
        renderStep();
        buildRail();
      }
    });
    el("mp-next").addEventListener("click", function () {
      if (idx < steps.length - 1) {
        idx++;
        renderStep();
        buildRail();
      }
    });
    el("mp-mark").addEventListener("click", function () {
      var p = loadProgress();
      p[steps[idx].id] = true;
      saveProgress(p);
      if (idx < steps.length - 1) idx++;
      renderStep();
      buildRail();
    });
    el("mp-reset").addEventListener("click", function () {
      if (!confirm("Clear all step completion marks?")) return;
      saveProgress({});
      buildRail();
    });
  }

  function initMasterVars() {
    var editor = el("mv-editor");
    var jsonHost = el("mv-json-preview");
    if (!editor) return;

    function refreshJsonFromYaml() {
      /* lightweight: show stored JSON; full YAML parse not required for smoke */
      jsonHost.textContent = JSON.stringify(flat, null, 2);
    }

    fetch("master-vars.yaml")
      .then(function (r) {
        return r.text();
      })
      .then(function (txt) {
        try {
          var saved = localStorage.getItem(MV_LS);
          editor.value = saved || txt;
        } catch (e) {
          editor.value = txt;
        }
        refreshJsonFromYaml();
      })
      .catch(function () {
        editor.value = "# could not load master-vars.yaml";
      });

    el("mv-copy-yaml").addEventListener("click", function () {
      navigator.clipboard.writeText(editor.value).catch(function () {});
    });
    el("mv-download-yaml").addEventListener("click", function () {
      var a = document.createElement("a");
      a.href =
        "data:text/yaml;charset=utf-8," + encodeURIComponent(editor.value);
      a.download = "master-vars.yaml";
      a.click();
    });
    el("mv-download-json").addEventListener("click", function () {
      fetch("master-vars.json")
        .then(function (r) {
          return r.text();
        })
        .then(function (t) {
          var a = document.createElement("a");
          a.href = "data:application/json," + encodeURIComponent(t);
          a.download = "master-vars.json";
          a.click();
        });
    });
    el("mv-save-local").addEventListener("click", function () {
      try {
        localStorage.setItem(MV_LS, editor.value);
        el("mv-status").textContent = "Saved to browser localStorage.";
      } catch (e) {
        el("mv-status").textContent = "Save failed.";
      }
    });
    el("mv-reload").addEventListener("click", function () {
      try {
        localStorage.removeItem(MV_LS);
      } catch (e) {}
      location.reload();
    });
  }

  function init() {
    if (!steps.length) return;
    buildRail();
    renderStep();
    initNav();
    initMasterVars();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();