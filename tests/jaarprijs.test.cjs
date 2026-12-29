const assert = require("node:assert/strict");
const compare = require("../assets/jaarprijs.js");
assert.deepEqual(compare(2000,1500), {a:78000, b:67600, difference:10400, cheaper:"B"});
assert.deepEqual(compare(7200,1500), {a:234000, b:234000, difference:0, cheaper:null});
assert.equal(compare(7201,1500).cheaper, "A");
assert.equal(compare(7201,1500).difference, 2);
assert.equal(compare(0,0).difference, 17400);
for (const bad of [NaN,Infinity,-1,100000,1.5,"",undefined]) {
  assert.equal(compare(bad,0),null);
  assert.equal(compare(0,bad),null);
}
console.log("Annual comparison, crossover, rounding and input limits checked.");
