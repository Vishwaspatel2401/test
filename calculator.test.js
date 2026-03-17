const { add, subtract, multiply, divide } = require('./calculator');
const { test } = require('node:test');
const assert = require('node:assert');

test('add works', () => assert.strictEqual(add(2, 3), 5));
test('subtract works', () => assert.strictEqual(subtract(5, 3), 2));
test('multiply works', () => assert.strictEqual(multiply(3, 4), 12));
test('divide works', () => assert.strictEqual(divide(10, 2), 5));
test('divide by zero throws', () => {
  assert.throws(() => divide(5, 0), /Cannot divide by zero/);
});
