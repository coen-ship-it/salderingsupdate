const assert = require('node:assert/strict');
const estimate = require('../assets/flevoland.js');

// Articles 5 and 10 of the provincial scheme, including the boundary cases.
for (const [price, kwh, amount] of [
  ['2.999,99', '5', 0], ['3000', '4,999', 0], ['3.000', '5', 750],
  ['3600', '5.024', 900], ['4.200,40', '5,28', 1050.10],
  ['5000', '20', 1250], ['6200', '20', 1250], ['5000', '20,001', 0]
]) {
  const result = estimate(price, kwh);
  assert.equal(result.amount, amount);
  assert.equal(result.reasons.length > 0, amount === 0);
}
assert.equal(estimate('1458', '2,4').reasons.length, 2);
for (const invalid of ['', 'NaN', '-1', '0', '1e4', '3.50.0', '30 kWh', '€ 4.500']) {
  assert.equal(estimate(invalid, '10'), null);
  assert.equal(estimate('3500', invalid), null);
}
console.log('Flevoland thresholds, cap, Dutch decimal input and invalid values passed.');
