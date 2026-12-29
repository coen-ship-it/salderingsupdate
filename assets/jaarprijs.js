(function () {
  "use strict";
  // All rates and amounts are in cents. Compute the difference before formatting.
  function compare(taken, returned) {
    if (![taken, returned].every(n => Number.isInteger(n) && n >= 0 && n <= 99999)) return null;
    const a = 30 * taken + 12000 + 15000 - 6 * returned;
    const b = 32 * taken + 9600 - 4 * returned;
    return {a, b, difference: Math.abs(a - b), cheaper: a === b ? null : a < b ? "A" : "B"};
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = compare;
    return;
  }
  const byId = name => document.getElementById("annual-" + name);
  const fields = [byId("in"), byId("out")];
  const euros = cents => (cents / 100).toLocaleString("nl-NL", {
    style: "currency", currency: "EUR", minimumFractionDigits: cents % 100 ? 2 : 0
  });
  function render(event) {
    const result = compare(...fields.map(input => input.valueAsNumber));
    byId("a").textContent = result ? euros(result.a) : "—";
    byId("b").textContent = result ? euros(result.b) : "—";
    if (!result) {
      byId("result").textContent = "Vul voor beide waarden een heel aantal kWh van 0 tot en met 99.999 in.";
      return;
    }
    byId("result").textContent = result.cheaper
      ? result.cheaper + " is in dit voorbeeld " + euros(result.difference) + " per jaar goedkoper."
      : "Beide contracten kosten in dit voorbeeld evenveel.";
    if (event && event.isTrusted && window.SalderingsAffiliateTracking) {
      window.SalderingsAffiliateTracking.trackCalculator("jaarprijs");
    }
  }
  fields.forEach(input => {
    input.readOnly = false;
    input.addEventListener("input", render);
  });
  render();
}());
