const assert = require('node:assert/strict');
const {refresh, install} = require('../assets/battery-offers.js');
const expiry = '2026-11-21T00:00:00+01:00';
function section(value) { return {hidden:true, getAttribute:()=>value}; }
const valid = section(expiry), invalid = section('not-a-date');
const doc = {querySelectorAll:sel=>sel === "[data-offer-until]" ? [valid, invalid] : []};
assert.equal(refresh(doc, Date.parse('2026-11-20T22:59:59Z')), Date.parse(expiry));
assert.equal(valid.hidden, false);
assert.equal(invalid.hidden, true);
assert.equal(refresh(doc, Date.parse('2026-11-20T23:00:00Z')), Infinity);
assert.equal(valid.hidden, true, 'Hide at the Dutch expiry boundary, not one day later');
const oldNow = Date.now;
// Een prijs mag verdwijnen terwijl de gecontroleerde kooproute zichtbaar blijft.
const price = section('2026-12-01T00:00:00+01:00');
const offer = section('2026-12-03T00:00:00+01:00');
const offersDoc = {querySelectorAll:()=>[offer, price]};
assert.equal(refresh(offersDoc, Date.parse('2026-11-30T22:59:59Z')), Date.parse('2026-11-30T23:00:00Z'));
assert.equal(price.hidden, false);
assert.equal(offer.hidden, false);
assert.equal(refresh(offersDoc, Date.parse('2026-11-30T23:00:00Z')), Date.parse('2026-12-02T23:00:00Z'));
assert.equal(price.hidden, true);
assert.equal(offer.hidden, false);
assert.equal(refresh(offersDoc, Date.parse('2026-12-02T23:00:00Z')), Infinity);
assert.equal(offer.hidden, true);
// Een kortingscode vervalt eerst; prijzen en gewone kooplinks blijven bruikbaar.
const code = section('2026-12-08T00:00:00+01:00');
const currentPrice = section('2026-12-10T00:00:00+01:00');
const route = section('2026-12-11T00:00:00+01:00');
const phasedDoc = {querySelectorAll:()=>[route, currentPrice, code]};
assert.equal(refresh(phasedDoc, Date.parse('2026-12-07T22:59:59Z')), Date.parse('2026-12-07T23:00:00Z'));
assert.deepEqual([code.hidden, currentPrice.hidden, route.hidden], [false, false, false]);
assert.equal(refresh(phasedDoc, Date.parse('2026-12-07T23:00:00Z')), Date.parse('2026-12-09T23:00:00Z'));
assert.deepEqual([code.hidden, currentPrice.hidden, route.hidden], [true, false, false]);
assert.equal(refresh(phasedDoc, Date.parse('2026-12-09T23:00:00Z')), Date.parse('2026-12-10T23:00:00Z'));
assert.deepEqual([code.hidden, currentPrice.hidden, route.hidden], [true, true, false]);
assert.equal(refresh(phasedDoc, Date.parse('2026-12-10T23:00:00Z')), Infinity);
assert.equal(route.hidden, true);
let timer;
try {
  Date.now = ()=>Date.parse('2026-11-20T22:59:59Z');
  install({setTimeout:(fn,delay)=>{timer={fn,delay};}}, doc);
  assert.equal(timer.delay,1000);
  Date.now = ()=>Date.parse(expiry);
  timer.fn();
  assert.equal(valid.hidden,true,'An already-open page must also expire');
  let scrolled = 0;
  valid.hasAttribute = ()=>true;
  valid.scrollIntoView = ()=>{scrolled++;};
  doc.getElementById = ()=>valid;
  const win = {location:{hash:'#tijdelijke-batterijprijzen'},setTimeout:()=>{}};
  Date.now = ()=>Date.parse('2026-11-14T12:00:00Z');
  install(win,doc);
  assert.equal(scrolled,1,'Direct fragment URLs must scroll after revealing the offers');
  Date.now = ()=>Date.parse(expiry);
  install(win,doc);
  assert.equal(scrolled,1,'Never scroll to an expired hidden section');
} finally { Date.now = oldNow; }
// The capacity choice must survive price expiry. No external link is triggered.
const status = {};
const buttons = ['all', 'small', 'large'].map(capacity => ({
  dataset: {capacity},
  setAttribute(name, state) { this[name] = state; },
  addEventListener(name, fn) { this[name] = fn; }
}));
const group = {hidden:true, querySelectorAll:()=>buttons, querySelector:()=>status};
const cards = [2400,2700,5024,5280,8000].map(storageWh=>({dataset:{storageWh}}));
const panel = {querySelector:()=>group, querySelectorAll:()=>cards};
let follow;
const page = {
  querySelectorAll:sel=>sel === '.battery-deals' ? [panel] : [price],
  addEventListener(name, fn) { assert.equal(name, 'click'); follow = fn; }
};
install({setTimeout:()=>{}}, page);
assert.equal(group.hidden, false);
for (const [index, visible] of [[1,[2400,2700]],[2,[5024,5280,8000]],[0,[2400,2700,5024,5280,8000]]]) {
  buttons[index].click();
  refresh(page, Infinity);
  assert.deepEqual(cards.filter(c=>!c.hidden).map(c=>c.dataset.storageWh), visible);
  assert.equal(status.textContent, visible.length + ' van 5 modellen');
  assert.deepEqual(buttons.filter(b=>b['aria-pressed']==='true'), [buttons[index]]);
}
for (const [compare, count] of [['small',2],['large',3],[undefined,5]]) {
  const jump = {button:0, target:{closest:()=>({dataset:{compare}})}};
  follow(jump);
  assert.equal(cards.filter(c=>!c.hidden).length, count);
  follow({...jump, ctrlKey:true, target:{closest:()=>({dataset:{compare:'other'}})}});
  assert.equal(cards.filter(c=>!c.hidden).length, count);
}
console.log('Battery offer expiry and capacity checks passed');
