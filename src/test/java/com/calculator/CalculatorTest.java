package com.calculator;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CalculatorTest {

    private final Calculator calc = new Calculator();

    @Test
    void testAdd() {
        assertEquals(5, calc.add(2, 3));
        assertEquals(0, calc.add(-1, 1));
        assertEquals(0, calc.add(0, 0));
    }

    @Test
    void testSubtract() {
        assertEquals(2, calc.subtract(5, 3));
        assertEquals(-5, calc.subtract(0, 5));
    }

    @Test
    void testMultiply() {
        assertEquals(12, calc.multiply(3, 4));
        assertEquals(-10, calc.multiply(-2, 5));
        assertEquals(0, calc.multiply(0, 100));
    }

    @Test
    void testDivide() {
        assertEquals(5.0, calc.divide(10, 2));
        assertEquals(3.5, calc.divide(7, 2));
    }

    @Test
    void testDivideByZero() {
        assertThrows(ArithmeticException.class, () -> calc.divide(5, 0));
    }

    @Test
    void testSquareRoot() {
        assertEquals(3.0, calc.squareRoot(9));
        assertEquals(0.0, calc.squareRoot(0));
    }

    @Test
    void testSquareRootNegative() {
        assertThrows(ArithmeticException.class, () -> calc.squareRoot(-1));
    }
}
