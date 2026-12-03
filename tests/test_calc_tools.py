import pytest

from calc_agent.calc_tools import add, divide, multiply, subtract


def test_ordinary_whole_numbers_give_expected_results():
    assert add(3, 4) == 7
    assert subtract(10, 3) == 7
    assert multiply(6, 7) == 42
    assert divide(8, 2) == 4


def test_divide_with_remainder_returns_true_division_not_floor():
    assert divide(7, 2) == 3.5


def test_divide_by_zero_raises_zero_division_error_naming_zero():
    with pytest.raises(ZeroDivisionError, match="(?i)zero"):
        divide(1, 0)
