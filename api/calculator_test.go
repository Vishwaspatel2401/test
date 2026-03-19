package main

import (
	"testing"
)

func TestAdd(t *testing.T) {
	if Add(2, 3) != 5 { t.Error("expected 5") }
	if Add(-1, 1) != 0 { t.Error("expected 0") }
}

func TestSubtract(t *testing.T) {
	if Subtract(5, 3) != 2 { t.Error("expected 2") }
}

func TestMultiply(t *testing.T) {
	if Multiply(3, 4) != 12 { t.Error("expected 12") }
}

func TestDivide(t *testing.T) {
	result, err := Divide(10, 2)
	if err != nil || result != 5 { t.Error("expected 5, no error") }
	_, err = Divide(5, 0)
	if err == nil { t.Error("expected error") }
}
