(function (root) {
  "use strict";
  function refresh(doc, now) {
    var next = Infinity;
    doc.querySelectorAll("[data-offer-until]").forEach(function (section) {
      var expiry = Date.parse(section.getAttribute("data-offer-until"));
      section.hidden = !Number.isFinite(expiry) || now >= expiry;
      if (!section.hidden) next = Math.min(next, expiry);
    });
    return next;
  }
  function enableFilters(section, doc) {
    var group = section.querySelector(".deal-filters");
    if (!group) return;
    var buttons = group.querySelectorAll("button[data-capacity]");
    var cards = section.querySelectorAll("[data-storage-wh]");
    function select(active) {
      var choice = active.dataset.capacity;
      var count = 0;
      cards.forEach(function (card) {
        var wh = Number(card.dataset.storageWh);
        card.hidden = (choice === "small" && wh >= 3000) || (choice === "large" && wh < 5000);
        if (!card.hidden) count++;
      });
      buttons.forEach(function (button) {
        button.setAttribute("aria-pressed", String(button === active));
      });
      group.querySelector("[role=status]").textContent = count + " van " + cards.length + " modellen";
    }
    buttons.forEach(function (button) {
      button.addEventListener("click", function () { select(button); });
    });
    // Keep the native fragment link as a fallback without JavaScript.
    doc.addEventListener("click", function (event) {
      if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey ||
          event.shiftKey || event.altKey || !event.target.closest) return;
      var link = event.target.closest('a[href="#tijdelijke-batterijprijzen"]');
      if (!link) return;
      var choice = link.dataset.compare || "all";
      select(Array.from(buttons).find(function (b) { return b.dataset.capacity === choice; }) || buttons[0]);
    });
    select(buttons[0]);
    group.hidden = false;
  }
  function install(win, doc) {
    doc.querySelectorAll(".battery-deals").forEach(function (section) { enableFilters(section, doc); });
    function update() {
      var now = Date.now();
      var next = refresh(doc, now);
      if (Number.isFinite(next)) win.setTimeout(update, Math.min(next - now, 2147483647));
    }
    update();
    if (win.location && win.location.hash) {
      var target = doc.getElementById(win.location.hash.slice(1));
      if (target && target.hasAttribute("data-offer-until") && !target.hidden) target.scrollIntoView();
    }
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {refresh: refresh, install: install};
  } else {
    install(root, root.document);
  }
}(typeof window !== "undefined" ? window : globalThis));
