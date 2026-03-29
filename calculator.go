package main

import (
	"errors"
	"math"
)

// Add returns the sum of a and b.
func Add(a, b int) int {
	return a + b
}

// Subtract returns a minus b.
func Subtract(a, b int) int {
	return a - b
}

// Multiply returns the product of a and b.
func Multiply(a, b int) int {
	return a * b
}

// Divide returns a divided by b.
// Returns an error if b is zero.
func Divide(a, b int) (float64, error) {
	if b == 0 {
		return 0, errors.New("cannot divide by zero")
	}
	return float64(a) / float64(b), nil
}

// SquareRoot returns the square root of n.
// Returns an error if n is negative.
func SquareRoot(n float64) (float64, error) {
	if n < 0 {
		return 0, errors.New("cannot take square root of negative number")
	}
	return math.Sqrt(n), nil
}

func main() {}
