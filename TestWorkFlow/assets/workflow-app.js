(function () {
  "use strict";
  var STORAGE_KEY = "testWorkflowPod1_v1";
  var steps = window.TW_STEPS || [];
  var state = { index: 0, values: {}, done: {} };

  function loadState() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        var s = JSON.parse(raw);
        if (s && typeof s === "object") state = Object.assign(state, s);
      }
    } catch (e) { /* ignore */ }
  }
  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) { /* ignore */ }
  }

  function esc(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getValues(step) {
    var base = state.values[step.id];
    if (!base) {
      base = {};
      step.fields.forEach(function (f) {
        if (f.preset !== undefined) base[f.id] = f.preset;
      });
      state.values[step.id] = base;
    }
    return base;
  }

  function validateStep(step, vals) {
    var errs = [];
    step.fields.forEach(function (f) {
      if (f.readonly || f.type === "note") return;
      var v = vals[f.id];
      if (f.required && (v === undefined || v === null || String(v).trim() === "")) {
        errs.push(f.label + " is required");
      }
      if (f.type === "number" && v !== undefined && v !== "") {
        var n = Number(v);
        if (Number.isNaN(n)) errs.push(f.label + " must be a number");
        else {
          if (f.min != null && n < f.min) errs.push(f.label + " must be ≥ " + f.min);
          if (f.max != null && n > f.max) errs.push(f.label + " must be ≤ " + f.max);
        }
      }
    });
    if (step.id === "vlan-static" || step.id === "vlan-dynamic") {
      var from = Number(vals.from);
      var to = Number(vals.to);
      if (!Number.isNaN(from) && !Number.isNaN(to) && from > to) errs.push("Range from must be ≤ to");
    }
    return errs;
  }

  function buildNac(step, vals) {
    var y = "";
    switch (step.template) {
      case "vlanPool":
        y =
          "apic:\n  access_policies:\n    vlan_pools:\n    - name: " +
          vals.name +
          "\n      allocation: " +
          vals.allocation +
          "\n      ranges:\n      - from: " +
          vals.from +
          "\n        to: " +
          vals.to;
        break;
      case "physDom":
        y =
          "apic:\n  access_policies:\n    physical_domains:\n    - name: " +
          vals.name +
          "\n      vlan_pool: " +
          vals.vlan_pool;
        break;
      case "l3Dom":
        y = "apic:\n  access_policies:\n    routed_domains:\n    - name: " + vals.name;
        break;
      case "vmmDom":
        y =
          "apic:\n  fabric_policies:\n    vmware_vmm_domains:\n    - name: " +
          vals.name +
          "\n      vlan_pool: " +
          vals.vlan_pool +
          "\n      aaep: " +
          vals.aaep;
        break;
      case "aaep":
        y =
          "apic:\n  access_policies:\n    aaeps:\n    - name: " +
          vals.name +
          "\n      physical_domains:\n      - " +
          String(vals.domains).split(/,\s*/).join("\n      - ");
        break;
      case "aaepL3":
        y =
          "apic:\n  access_policies:\n    aaeps:\n    - name: " +
          vals.name +
          "\n      routed_domains:\n      - " +
          vals.domains;
        break;
      case "aaepVmm":
        y =
          "apic:\n  access_policies:\n    aaeps:\n    - name: " +
          vals.name +
          "\n      vmm_domains:\n      - " +
          vals.vmm;
        break;
      case "ipgAccess":
      case "ipgPc":
      case "ipgVpc":
        y = "apic:\n  access_policies:\n    leaf_interface_policy_groups:\n    - name: " + vals.name + "\n      aaep: " + vals.aaep;
        break;
      case "tenant":
        y =
          "apic:\n  tenants:\n  - name: " +
          vals.tenant +
          "\n    vrfs:\n    - name: " +
          vals.vrf;
        break;
      case "filter":
        y = "apic:\n  tenants:\n  - name: aci_p01_tenant\n    filters:\n    - name: " + vals.name;
        break;
      case "contract":
        y =
          "apic:\n  tenants:\n  - name: aci_p01_tenant\n    contracts:\n    - name: " +
          vals.contract +
          "\n      subjects:\n      - name: " +
          vals.subject +
          "\n        filters:\n        - " +
          vals.filter;
        break;
      case "l3out":
        y =
          "apic:\n  tenants:\n  - name: aci_p01_tenant\n    l3outs:\n    - name: " +
          vals.name +
          "\n      vrf: " +
          vals.vrf +
          "\n      l3_domain: " +
          vals.l3dom +
          "\n      ospf:\n        area: " +
          vals.ospf_area;
        break;
      case "bd":
      case "bdL2":
        y =
          "apic:\n  tenants:\n  - name: aci_p01_tenant\n    bridge_domains:\n    - name: " +
          vals.name +
          "\n      vrf: " +
          (vals.vrf || "aci_p01_vrf") +
          (vals.subnet ? "\n      subnets:\n      - ip: " + vals.subnet : "");
        break;
      case "epgVmm":
        y =
          "apic:\n  tenants:\n  - name: aci_p01_tenant\n    application_profiles:\n    - name: " +
          vals.ap +
          "\n      endpoint_groups:\n      - name: " +
          (vals.epg_web || vals.epg) +
          "\n        bridge_domain: " +
          vals.bd_web +
          "\n        vmware_vmm_domains:\n        - " +
          vals.domain;
        break;
      case "epgStatic":
        y =
          "apic:\n  tenants:\n  - name: aci_p01_tenant\n    application_profiles:\n    - name: " +
          vals.ap +
          "\n      endpoint_groups:\n      - name: " +
          vals.epg_web +
          "\n        physical_domains:\n        - " +
          vals.domain +
          "\n        static_ports:\n        - path: " +
          vals.static_path +
          "\n          encap: " +
          vals.vlan;
        break;
      case "esg":
        y = "apic:\n  tenants:\n  - name: aci_p01_tenant\n    application_profiles:\n    - name: aci_p01_ap\n      endpoint_security_groups:\n      - name: " + vals.name;
        break;
      case "useg":
        y =
          "apic:\n  tenants:\n  - name: aci_p01_tenant\n    application_profiles:\n    - name: aci_p01_ap\n      useg_epgs:\n      - name: " +
          vals.name +
          "\n        attributes:\n        - type: vm-name\n          operator: contains\n          value: '" +
          vals.match +
          "'";
        break;
      case "epgMsite":
        y =
          "apic:\n  tenants:\n  - name: msite_p01_tenant\n    application_profiles:\n    - name: " +
          vals.ap +
          "\n      endpoint_groups:\n      - name: " +
          vals.epg_web;
        break;
      default:
        y = "# " + step.title + "\n# Example only — align with " + (step.guiRef || "/aci-gui/") + "\n" + JSON.stringify(vals, null, 2);
    }
    return y;
  }

  function buildRest(step, vals) {
    var name = vals.name || vals.tenant || vals.ap || step.title;
    return {
      example: true,
      step: step.id,
      title: step.title,
      apicClass: step.apicClass,
      guiPath: step.guiPath,
      attributes: vals,
      comment: "Documentation only. Do not POST from this page."
    };
  }

  function renderRail() {
    var rail = document.getElementById("tw-rail");
    if (!rail) return;
    var html = '<p class="tw-progress"><span id="tw-progress-text"></span></p>';
    ["access", "tenant"].forEach(function (track) {
      html += '<div class="tw-track-h">' + (track === "access" ? "Access policies ↓" : "Tenant policies ↓") + "</div>";
      steps
        .filter(function (s) {
          return s.track === track;
        })
        .forEach(function (s) {
          var cls = "tw-step-btn";
          if (steps[state.index].id === s.id) cls += " on";
          if (state.done[s.id]) cls += " done";
          if (s.join) cls += " join";
          html +=
            '<button type="button" class="' +
            cls +
            '" data-step-id="' +
            esc(s.id) +
            '"><span class="ord">' +
            s.order +
            ".</span> " +
            esc(s.title) +
            "</button>";
        });
    });
    rail.innerHTML = html;
    rail.querySelectorAll("[data-step-id]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var id = btn.getAttribute("data-step-id");
        var idx = steps.findIndex(function (s) {
          return s.id === id;
        });
        if (idx >= 0) {
          state.index = idx;
          saveState();
          render();
        }
      });
    });
    var doneCount = Object.keys(state.done).length;
    var pt = document.getElementById("tw-progress-text");
    if (pt) pt.textContent = doneCount + " / " + steps.length + " steps marked complete";
  }

  function renderForm(step) {
    var vals = getValues(step);
    var errs = validateStep(step, vals);
    var fieldsHtml = "";
    if (step.note) fieldsHtml += '<p class="tw-note">' + esc(step.note) + "</p>";
    step.fields.forEach(function (f) {
      var id = "fld-" + step.id + "-" + f.id;
      var val = vals[f.id];
      if (f.type === "checkbox") {
        fieldsHtml +=
          '<div class="row"><label for="' +
          id +
          '">' +
          esc(f.label) +
          ':</label><input type="checkbox" id="' +
          id +
          '" data-field="' +
          esc(f.id) +
          '"' +
          (val ? " checked" : "") +
          (f.readonly ? " disabled" : "") +
          "></div>";
        return;
      }
      if (f.type === "segment" && f.options) {
        fieldsHtml += '<div class="row"><label>' + esc(f.label) + ':</label><div class="seg" data-field="' + esc(f.id) + '">';
        f.options.forEach(function (opt) {
          var v = typeof opt === "object" ? opt.v : opt;
          var l = typeof opt === "object" ? opt.l : opt;
          fieldsHtml +=
            '<button type="button" class="' +
            (String(val) === String(v) ? "on" : "") +
            '" data-seg-val="' +
            esc(v) +
            '">' +
            esc(l) +
            "</button>";
        });
        fieldsHtml += "</div></div>";
        return;
      }
      if (f.type === "select") {
        fieldsHtml += '<div class="row"><label for="' + id + '">' + esc(f.label) + ':</label><select id="' + id + '" data-field="' + esc(f.id) + '"' + (f.readonly ? " disabled" : "") + ">";
        (f.options || []).forEach(function (opt) {
          fieldsHtml += '<option value="' + esc(opt) + '"' + (String(val) === String(opt) ? " selected" : "") + ">" + esc(opt) + "</option>";
        });
        fieldsHtml += "</select></div>";
        return;
      }
      if (f.type === "textarea") {
        fieldsHtml +=
          '<div class="row top"><label for="' +
          id +
          '">' +
          esc(f.label) +
          ':</label><textarea id="' +
          id +
          '" rows="3" data-field="' +
          esc(f.id) +
          '"' +
          (f.readonly ? " readonly" : "") +
          ">" +
          esc(val != null ? val : "") +
          "</textarea></div>";
        return;
      }
      var inv = errs.length && f.required && !String(val || "").trim() ? " invalid" : "";
      fieldsHtml +=
        '<div class="row"><label for="' +
        id +
        '">' +
        esc(f.label) +
        ':</label><input type="' +
        (f.type === "number" ? "number" : "text") +
        '" class="' +
        inv +
        '" id="' +
        id +
        '" data-field="' +
        esc(f.id) +
        '" value="' +
        esc(val != null ? val : "") +
        '"' +
        (f.readonly ? " readonly" : "") +
        (f.min != null ? ' min="' + f.min + '"' : "") +
        (f.max != null ? ' max="' + f.max + '"' : "") +
        "></div>";
      if (f.hint) fieldsHtml += '<div class="field-msg" style="color:var(--muted)">' + esc(f.hint) + "</div>";
    });
    if (errs.length) {
      fieldsHtml += '<p class="field-msg" style="grid-column:1/-1;color:#dc2626;margin:0 0 8px">' + esc(errs.join(" · ")) + "</p>";
    }
    return { fieldsHtml: fieldsHtml, errs: errs };
  }

  var previewMode = "yaml";

  function render() {
    var step = steps[state.index];
    if (!step) return;
    renderRail();
    var title = document.getElementById("tw-title");
    var meta = document.getElementById("tw-meta");
    var join = document.getElementById("tw-join-banner");
    var formHost = document.getElementById("tw-form-host");
    var preview = document.getElementById("tw-preview-body");
    if (title) title.textContent = step.order + ". " + step.title;
    if (meta) {
      meta.innerHTML =
        '<span><strong>Dialog:</strong> ' +
        esc(step.dialog) +
        "</span>" +
        '<span><strong>APIC:</strong> <code>' +
        esc(step.apicClass) +
        "</code></span>" +
        (step.guiRef ? '<span><a href="' + esc(step.guiRef) + '">Static GUI reference →</a></span>' : "");
    }
    if (join) {
      join.className = "tw-join-banner" + (step.join ? " show" : "");
      join.textContent =
        "Join point: EPG domain attachments link the Access track (domains / AAEP / VMM) to tenant EPGs.";
    }
    var form = renderForm(step);
    if (formHost) {
      formHost.innerHTML =
        '<div class="apic apic-nx">' +
        '<div class="hd"><span>' +
        esc(step.dialog) +
        '</span><span class="sub">' +
        esc(step.guiPath) +
        "</span></div>" +
        '<div class="bd">' +
        form.fieldsHtml +
        '<p class="tw-example-flag"><strong>Example only.</strong> No APIC writes are performed from this workflow page.</p>' +
        "</div>" +
        '<div class="ft"><button type="button" class="btn ghost" id="tw-reset-step">Reset step</button></div></div>';
      bindForm(step);
    }
    var vals = getValues(step);
  if (preview) {
      var text =
        previewMode === "json"
          ? JSON.stringify(buildRest(step, vals), null, 2)
          : previewMode === "rest"
            ? JSON.stringify(buildRest(step, vals), null, 2)
            : buildNac(step, vals);
      preview.textContent = text;
    }
    document.querySelectorAll(".tw-preview-tabs button").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-mode") === previewMode);
    });
    var prev = document.getElementById("tw-prev");
    var next = document.getElementById("tw-next");
    if (prev) prev.disabled = state.index <= 0;
    if (next) next.disabled = state.index >= steps.length - 1;
  }

  function bindForm(step) {
    var vals = getValues(step);
    document.querySelectorAll("#tw-form-host [data-field]").forEach(function (el) {
      var key = el.getAttribute("data-field");
      function upd() {
        if (el.type === "checkbox") vals[key] = el.checked;
        else vals[key] = el.value;
        saveState();
        render();
      }
      el.addEventListener("change", upd);
      el.addEventListener("input", upd);
    });
    document.querySelectorAll("#tw-form-host .seg").forEach(function (seg) {
      var key = seg.getAttribute("data-field");
      seg.querySelectorAll("button[data-seg-val]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          vals[key] = btn.getAttribute("data-seg-val");
          saveState();
          render();
        });
      });
    });
    var reset = document.getElementById("tw-reset-step");
    if (reset) {
      reset.addEventListener("click", function () {
        delete state.values[step.id];
        saveState();
        render();
      });
    }
  }

  function fillPod1() {
    var step = steps[state.index];
    var vals = {};
    step.fields.forEach(function (f) {
      if (f.preset !== undefined) vals[f.id] = f.preset;
    });
    state.values[step.id] = vals;
    saveState();
    render();
  }

  function markDone() {
    var step = steps[state.index];
    var vals = getValues(step);
    var errs = validateStep(step, vals);
    if (errs.length && !step.readOnly) {
      alert("Fix validation: " + errs.join("; "));
      return;
    }
    state.done[step.id] = true;
    saveState();
    if (state.index < steps.length - 1) {
      state.index += 1;
      saveState();
    }
    render();
  }

  function init() {
    loadState();
    if (state.index >= steps.length) state.index = 0;
    document.getElementById("tw-fill-pod1") &&
      document.getElementById("tw-fill-pod1").addEventListener("click", fillPod1);
    document.getElementById("tw-mark-done") &&
      document.getElementById("tw-mark-done").addEventListener("click", markDone);
    document.getElementById("tw-prev") &&
      document.getElementById("tw-prev").addEventListener("click", function () {
        if (state.index > 0) {
          state.index -= 1;
          saveState();
          render();
        }
      });
    document.getElementById("tw-next") &&
      document.getElementById("tw-next").addEventListener("click", function () {
        if (state.index < steps.length - 1) {
          state.index += 1;
          saveState();
          render();
        }
      });
    document.getElementById("tw-reset-all") &&
      document.getElementById("tw-reset-all").addEventListener("click", function () {
        if (confirm("Clear all workflow progress and field values for this browser?")) {
          state = { index: 0, values: {}, done: {} };
          saveState();
          render();
        }
      });
    document.querySelectorAll(".tw-preview-tabs button").forEach(function (btn) {
      btn.addEventListener("click", function () {
        previewMode = btn.getAttribute("data-mode") || "yaml";
        render();
      });
    });
    render();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();