/* "Your bus" garage: saved buses live only in this browser (localStorage key "oacdp-garage").
   Shape: { "buses": [{ "id", "name", "model", "chassis" }], "active": "<id>" }.
   Used by the header chip on every new page, the Your bus page and the parts pages
   (src/_parts_assets/parts.js reads the active bus's chassis number). */
(function () {
  "use strict";
  var KEY = "oacdp-garage";
  function load() {
    try {
      var g = JSON.parse(window.localStorage.getItem(KEY) || "null");
      if (g && Array.isArray(g.buses)) return g;
    } catch (e) { /* storage blocked or bad data: start empty */ }
    return { buses: [], active: null };
  }
  function save(g) {
    try { window.localStorage.setItem(KEY, JSON.stringify(g)); } catch (e) { /* not saved */ }
    document.dispatchEvent(new CustomEvent("oacdp-garage", { detail: g }));
  }
  function active(g) {
    g = g || load();
    for (var i = 0; i < g.buses.length; i++) if (g.buses[i].id === g.active) return g.buses[i];
    return g.buses[0] || null;
  }
  window.OACDPGarage = { load: load, save: save, active: active };

  function paintChip() {
    var chip = document.getElementById("st-chip");
    if (!chip) return;
    var b = active();
    chip.classList.toggle("st-has", !!b);
    chip.querySelector(".st-chip-t").textContent = b ? (b.name || "My bus") + (b.chassis ? ": " + b.chassis : "") : "Add your bus";
  }
  document.addEventListener("oacdp-garage", paintChip);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", paintChip); else paintChip();
})();
