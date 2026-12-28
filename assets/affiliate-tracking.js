(function (root) {
  "use strict";

  function isProduction(win) {
    return !!win.location && ["salderingsupdate.nl", "www.salderingsupdate.nl"].includes(win.location.hostname);
  }

  function trackCalculator(win, name) {
    if (!isProduction(win) || !["home", "impact-detail", "flevoland"].includes(name) || typeof win.gtag !== "function") return false;
    var measured = win.__salderingsCalculators || {};
    if (measured[name]) return false;
    try {
      win.gtag("event", "calculator_used", {calculator_name: name});
      measured[name] = true;
      win.__salderingsCalculators = measured;
      return true;
    } catch (_) {
      return false;
    }
  }

  function describe(href, partners) {
    var url;
    try { url = new URL(href); } catch (_) { return null; }
    if (url.protocol !== "https:") return null;
    var partner = partners.find(function (p) {
      var campaignKey = p.network === "awin" ? "awinmid" : "si";
      var publisherKey = p.network === "awin" ? "awinaffid" : "wi";
      return url.hostname === p.host && url.pathname === p.path &&
        url.searchParams.get(campaignKey) === p.campaign &&
        url.searchParams.get(publisherKey) === p.publisher;
    });
    if (!partner) return null;
    var ref = url.searchParams.get(partner.network === "awin" ? "clickref" : "ws") || "";
    // Only our public page/placement identifiers, never arbitrary query values.
    if (!/^[a-zA-Z0-9._-]{1,100}$/.test(ref)) ref = "unlabelled";
    return {
      affiliate_partner: partner.name,
      affiliate_network: partner.network,
      affiliate_campaign: partner.campaign,
      affiliate_placement: ref.includes("__") ? ref.split("__").slice(1).join("__") : "body",
      link_domain: partner.domain,
      link_id: ref,
      link_classes: "affiliate " + partner.network,
      outbound: true
    };
  }

  // Static links (including copied URLs and link previews) keep their original
  // placement. A UI activation is a signal, not proof of a person or a sale.
  function activationRef(data) {
    var ref = data.link_id;
    if (ref === "unlabelled" || ref.startsWith("ui-")) return null;
    // Keep both the page and the placement readable in Awin's 50-character report.
    if (data.affiliate_network === "awin" && ref.length > 47) {
      var split = ref.indexOf("__");
      if (split < 0) return null;
      var page = ref.slice(0, split);
      var placement = ref.slice(split + 2);
      var names = {
        "energiecontract-zonder-terugleverkosten-2027": "zonder-kosten",
        "zonnepanelen-offerte-2027": "offerte-zon",
        "salderingsregeling-stopt-1-januari-2027": "salderen-stopt",
        "afbouwplan-van-tafel-politieke-beslissing": "afbouwplan",
        "redelijke-terugleververgoeding-acm": "vergoeding-acm",
        "terugleververgoeding-verplicht-rechten": "vergoeding-rechten",
        "terugleververgoeding-2026-vergelijking": "vergoeding-2026",
        "dynamisch-vast-contract-zonnepanelen": "dynamisch-vast",
        "impact-saldering-berekenen-hoeveel-verlies-ik": "impact",
        "subsidie-thuisbatterij-2027-overzicht": "subsidie-accu-2027",
        "zonnepanelen-rendabel-na-2027": "rendabel-zon"
      };
      page = Object.prototype.hasOwnProperty.call(names, page) ? names[page] : page.slice(0, 24);
      ref = page + "__" + placement.slice(0, 45 - page.length);
    }
    return "ui-" + ref;
  }

  function markActivation(win, anchor, data) {
    var ref = activationRef(data);
    if (!ref || !anchor.relList || !anchor.relList.contains("sponsored")) return;
    var original = anchor.getAttribute("href");
    var key = data.affiliate_network === "awin" ? "clickref" : "ws";
    var pattern = new RegExp("([?&]" + key + "=)([A-Za-z0-9._-]+)(?=&|$)");
    var marked = original.replace(pattern, function (match, prefix, value) {
      return value === data.link_id ? prefix + ref : match;
    });
    if (marked === original) return;
    // Native navigation uses the activated URL. Never initiate a request here.
    anchor.setAttribute("href", marked);
    win.setTimeout(function () {
      if (anchor.getAttribute("href") === marked) anchor.setAttribute("href", original);
    }, 0);
  }

  function install(win, doc, partners) {
    if (!isProduction(win)) return;
    if (win.__salderingsAffiliateTracking) return;
    win.__salderingsAffiliateTracking = true;
    function record(event) {
      if (!event.isTrusted || event.defaultPrevented) return;
      if (event.type === "click" && event.button !== 0) return;
      if (event.type === "auxclick" && event.button !== 1) return;
      var anchor = event.target && event.target.closest && event.target.closest("a[href]");
      if (!anchor) return;
      if (anchor.getAttribute && anchor.getAttribute("href") === "#tijdelijke-batterijprijzen") {
        if (typeof win.gtag === "function") {
          try { win.gtag("event", "battery_compare_open"); } catch (_) { /* Optional. */ }
        }
        return;
      }
      var data = describe(anchor.href, partners);
      if (data) markActivation(win, anchor, data);
      if (!data || typeof win.gtag !== "function") return;
      // Leave navigation untouched; a blocked tag must not block an affiliate link.
      try { win.gtag("event", "affiliate_click", data); } catch (_) { /* Analytics is optional. */ }
    }
    doc.addEventListener("click", record);
    doc.addEventListener("auxclick", record);
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {describe: describe, install: install, trackCalculator: trackCalculator};
  } else {
    root.SalderingsAffiliateTracking = {trackCalculator: function (name) { return trackCalculator(root, name); }};
    install(root, root.document, root.SalderingsAffiliatePartners || []);
  }
}(typeof window !== "undefined" ? window : globalThis));
