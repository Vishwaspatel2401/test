const { add, subtract, multiply, divide } = require('../src/calculator');

test('add', () => {
  expect(add(2, 3)).toBe(5);
  expect(add(-1, 1)).toBe(0);
});

test('subtract', () => {
  expect(subtract(5, 3)).toBe(2);
  expect(subtract(0, 5)).toBe(-5);
});

test('multiply', () => {
  expect(multiply(3, 4)).toBe(12);
  expect(multiply(-2, 5)).toBe(-10);
});

test('divide', () => {
  expect(divide(10, 2)).toBe(5);
  expect(() => divide(5, 0)).toThrow("Cannot divide by zero");
});
