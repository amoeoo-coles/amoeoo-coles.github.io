(function (global) {
  "use strict";

  function pinIcon(num, color, approx) {
    var cls = "bb-pin" + (approx ? " bb-pin-approx" : "");
    return L.divIcon({
      className: "bb-marker",
      html: '<span class="' + cls + '" style="background:' + color + '">' + num + "</span>",
      iconSize: [28, 28],
      iconAnchor: [14, 14],
      popupAnchor: [0, -16]
    });
  }

  function escapeHtml(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function popupHtml(s, routeLabel) {
    var parts = ['<div class="bb-popup">', "<strong>" + escapeHtml(s.name) + "</strong>"];
    parts.push('<p class="meta">' + escapeHtml(routeLabel || s.routeLabel || "") + " · Stop " + escapeHtml(s.num) + "</p>");
    if (s.address) parts.push('<p class="meta">' + escapeHtml(s.address) + "</p>");
    if (s.times) parts.push('<p class="meta">' + escapeHtml(s.times) + "</p>");
    if (s.highlights) parts.push("<p>" + escapeHtml(s.highlights) + "</p>");
    if (s.approx) parts.push("<p class=\"meta\">Marker is approximate — confirm this board point in the Big Bus app.</p>");
    if (s.maps) parts.push('<p><a href="' + s.maps + '">Google Maps</a></p>');
    if (s.guide) parts.push('<p><a href="' + s.guide + '">Open in the 48-hour guide</a></p>');
    parts.push("</div>");
    return parts.join("");
  }

  function highlightList(id) {
    var nodes = document.querySelectorAll(".stop.is-active");
    for (var i = 0; i < nodes.length; i++) nodes[i].classList.remove("is-active");
    var items = document.querySelectorAll('.stop[data-stop-id="' + String(id).replace(/"/g, "") + '"]');
    if (!items.length) {
      var fallback = document.getElementById("stop-" + id);
      if (fallback) items = [fallback];
    }
    for (var j = 0; j < items.length; j++) items[j].classList.add("is-active");
    if (items.length && items[0].scrollIntoView) {
      items[0].scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function init(opts) {
    var el = document.getElementById(opts.id);
    if (!el || typeof L === "undefined") return null;
    var map = L.map(el, { scrollWheelZoom: true, maxZoom: 19 });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(map);

    var markersById = {};
    var markersByLL = {};
    var fitGroup = L.featureGroup();

    (opts.routes || []).forEach(function (route) {
      if (route.line && route.line.length) {
        var line = L.polyline(route.line, {
          color: route.color,
          weight: 4,
          opacity: 0.8,
          lineJoin: "round"
        });
        line.addTo(map);
        fitGroup.addLayer(line);
      }
      (route.stops || []).forEach(function (s) {
        var key = s.lat.toFixed(5) + "," + s.lon.toFixed(5);
        var m = markersByLL[key];
        if (!m) {
          m = L.marker([s.lat, s.lon], {
            icon: pinIcon(s.num, route.color, s.approx),
            title: s.name,
            riseOnHover: true
          });
          m.bindPopup(popupHtml(s, route.label), { maxWidth: 320 });
          m.on("click", function () { highlightList(s.id); });
          m.addTo(map);
          markersByLL[key] = m;
          fitGroup.addLayer(m);
        }
        markersById[s.id] = m;
      });
    });

    (opts.hotels || []).forEach(function (h) {
      var m = L.circleMarker([h.lat, h.lon], {
        radius: 9,
        color: "#fff",
        weight: 1.5,
        fillColor: "#c2410c",
        fillOpacity: 0.95
      });
      m.bindPopup("<strong>" + escapeHtml(h.name) + "</strong><br>" + escapeHtml(h.detail || ""));
      m.addTo(map);
      fitGroup.addLayer(m);
    });

    if (fitGroup.getLayers().length) map.fitBounds(fitGroup.getBounds().pad(0.16));
    setTimeout(function () { map.invalidateSize(); }, 250);

    function focusStop(id) {
      var m = markersById[id];
      if (!m) return;
      var z = map.getZoom();
      map.setView(m.getLatLng(), z < 15 ? 16 : Math.max(z, 15), { animate: true });
      m.openPopup();
      highlightList(id);
    }

    var listRoot = opts.listRoot ? document.getElementById(opts.listRoot) : document;
    if (listRoot) {
      var items = listRoot.querySelectorAll("[data-stop-id]");
      for (var i = 0; i < items.length; i++) {
        (function (item) {
          item.addEventListener("click", function (e) {
            if (e.target && e.target.closest && e.target.closest("a")) return;
            focusStop(item.getAttribute("data-stop-id"));
          });
          item.addEventListener("keydown", function (e) {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              focusStop(item.getAttribute("data-stop-id"));
            }
          });
        })(items[i]);
      }
    }

    return { map: map, focusStop: focusStop };
  }

  global.BigBusMap = { init: init };
})(window);
