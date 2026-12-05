"""Pytest tests for the calculator module."""

import pytest

from calculator import add, subtract, multiply, divide


class TestAdd:
    def test_add_positive_numbers(self):
        assert add(2, 3) == 5

    def test_add_negative_numbers(self):
        assert add(-2, -3) == -5

    def test_add_mixed_numbers(self):
        assert add(-2, 5) == 3

    def test_add_zero(self):
        assert add(0, 0) == 0

    def test_add_floats(self):
        assert add(1.5, 2.5) == 4.0


class TestSubtract:
    def test_subtract_positive_numbers(self):
        assert subtract(5, 3) == 2

    def test_subtract_negative_result(self):
        assert subtract(3, 5) == -2

    def test_subtract_negative_numbers(self):
        assert subtract(-2, -3) == 1

    def test_subtract_zero(self):
        assert subtract(5, 0) == 5

    def test_subtract_floats(self):
        assert subtract(5.5, 2.5) == 3.0


class TestMultiply:
    def test_multiply_positive_numbers(self):
        assert multiply(2, 3) == 6

    def test_multiply_by_zero(self):
        assert multiply(5, 0) == 0

    def test_multiply_negative_numbers(self):
        assert multiply(-2, -3) == 6

    def test_multiply_mixed_signs(self):
        assert multiply(-2, 3) == -6

    def test_multiply_floats(self):
        assert multiply(2.5, 4) == 10.0


class TestDivide:
    def test_divide_positive_numbers(self):
        assert divide(6, 3) == 2

    def test_divide_resulting_in_float(self):
        assert divide(7, 2) == 3.5

    def test_divide_negative_numbers(self):
        assert divide(-6, -3) == 2

    def test_divide_mixed_signs(self):
        assert divide(-6, 3) == -2

    def test_divide_zero_numerator(self):
        assert divide(0, 5) == 0

    def test_divide_by_zero_raises_value_error(self):
        with pytest.raises(ValueError):
            divide(5, 0)

    def test_divide_zero_by_zero_raises_value_error(self):
        with pytest.raises(ValueError):
            divide(0, 0)
