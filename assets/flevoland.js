(function () {
  'use strict';

  // Money uses Dutch thousands separators. Capacity can also be entered as 5.024 kWh.
  function readNumber(raw, money) {
    let text = raw.trim();
    if (money && /^\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?$/.test(text)) {
      text = text.replace(/\./g, '');
    }
    const format = money ? /^\d{1,9}(?:[.,]\d{1,2})?$/ : /^\d{1,5}(?:[.,]\d{1,3})?$/;
    return format.test(text) ? Number(text.replace(',', '.')) : NaN;
  }

  function estimate(cost, capacity) {
    const euros = readNumber(cost, true);
    const kwh = readNumber(capacity, false);
    if (!(euros > 0) || !(kwh > 0)) return null;
    const reasons = [];
    if (euros < 3000) reasons.push('De meetellende kosten zijn lager dan € 3.000 exclusief btw.');
    if (kwh < 5 || kwh > 20) reasons.push('De totale opslag valt buiten de grens van 5 tot en met 20 kWh.');
    const cents = Math.round(euros * 100);
    return {amount: reasons.length ? 0 : Math.min(1250, Math.round(cents / 4) / 100), reasons};
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = estimate;
    return;
  }
  const form = document.getElementById('flevo-form');
  const message = document.getElementById('flevo-result');
  const price = document.getElementById('flevo-cost');
  const capacity = document.getElementById('flevo-kwh');
  const currency = new Intl.NumberFormat('nl-NL', {style: 'currency', currency: 'EUR', minimumFractionDigits: 0, maximumFractionDigits: 2});
  form.addEventListener('input', () => {
    message.textContent = '';
    price.removeAttribute('aria-invalid');
    capacity.removeAttribute('aria-invalid');
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const result = estimate(price.value, capacity.value);
    if (!result) {
      const field = readNumber(price.value, true) > 0 ? capacity : price;
      field.setAttribute('aria-invalid', 'true');
      message.textContent = field === price ? 'Vul een positief bedrag in euro’s in, bijvoorbeeld 3500 of 3.500,50.' :
        'Vul de totale opslag in kWh in, bijvoorbeeld 5,28.';
      field.focus();
      return;
    }
    const headline = document.createElement('strong');
    headline.textContent = result.amount ? 'Maximaal ' + currency.format(result.amount) : '€ 0 volgens deze grenzen';
    message.replaceChildren(headline, result.reasons.join(' ') ||
      'De kosten en capaciteit passen binnen de grenzen. De provincie beoordeelt ook uw aanvraag, het gebruik en het beschikbare budget.');
    const next = document.createElement('a');
    next.href = result.amount ? '#documenten' : '#tijdelijke-batterijprijzen';
    next.textContent = result.amount ? 'Bekijk de benodigde documenten →' : 'Vergelijk batterijen zonder subsidie →';
    message.append(next);
    if (event.isTrusted && window.SalderingsAffiliateTracking) {
      window.SalderingsAffiliateTracking.trackCalculator('flevoland');
    }
  });
  form.hidden = false;
}());
