package main

import (
	"testing"
)

func TestAdd(t *testing.T) {
	if got := Add(2, 3); got != 5 {
		t.Errorf("Add(2, 3) = %d; want 5", got)
	}
	if got := Add(-1, 1); got != 0 {
		t.Errorf("Add(-1, 1) = %d; want 0", got)
	}
	if got := Add(0, 0); got != 0 {
		t.Errorf("Add(0, 0) = %d; want 0", got)
	}
}

func TestSubtract(t *testing.T) {
	if got := Subtract(5, 3); got != 2 {
		t.Errorf("Subtract(5, 3) = %d; want 2", got)
	}
	if got := Subtract(0, 5); got != -5 {
		t.Errorf("Subtract(0, 5) = %d; want -5", got)
	}
}

func TestMultiply(t *testing.T) {
	if got := Multiply(3, 4); got != 12 {
		t.Errorf("Multiply(3, 4) = %d; want 12", got)
	}
	if got := Multiply(-2, 5); got != -10 {
		t.Errorf("Multiply(-2, 5) = %d; want -10", got)
	}
	if got := Multiply(0, 100); got != 0 {
		t.Errorf("Multiply(0, 100) = %d; want 0", got)
	}
}

func TestDivide(t *testing.T) {
	result, err := Divide(10, 2)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if result != 5.0 {
		t.Errorf("Divide(10, 2) = %f; want 5.0", result)
	}
}

func TestDivideByZero(t *testing.T) {
	_, err := Divide(5, 0)
	if err == nil {
		t.Error("expected error for divide by zero, got nil")
	}
}

func TestSquareRoot(t *testing.T) {
	result, err := SquareRoot(9)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if result != 3.0 {
		t.Errorf("SquareRoot(9) = %f; want 3.0", result)
	}
}

func TestSquareRootNegative(t *testing.T) {
	_, err := SquareRoot(-1)
	if err == nil {
		t.Error("expected error for negative square root, got nil")
	}
}
