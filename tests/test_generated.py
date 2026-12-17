import pytest
from examples.buggy_code import (
    calculate_average,
    find_max,
    get_user_age,
    authenticate,
    calculate_expression
)


def test_calculate_average_normal():
    assert calculate_average([1, 2, 3, 4, 5]) == 3.0


def test_calculate_average_single_element():
    assert calculate_average([10]) == 10.0


def test_calculate_average_empty_list():
    with pytest.raises(ZeroDivisionError):
        calculate_average([])


def test_calculate_average_negative_numbers():
    assert calculate_average([-1, -2, -3]) == -2.0


def test_calculate_average_floats():
    assert calculate_average([1.5, 2.5, 3.5]) == 2.5


def test_find_max_normal():
    assert find_max([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]) == 9


def test_find_max_single_element():
    assert find_max([10]) == 10


def test_find_max_empty_list():
    with pytest.raises(ValueError):
        find_max([])


def test_find_max_negative_numbers():
    assert find_max([-1, -2, -3]) == -1


def test_find_max_floats():
    assert find_max([1.5, 2.5, 3.5]) == 3.5


def test_get_user_age_normal():
    user = {"name": "Alice", "age": 30}
    assert get_user_age(user) == 30


def test_get_user_age_missing_age():
    user = {"name": "Bob"}
    with pytest.raises(KeyError):
        get_user_age(user)


def test_get_user_age_invalid_type():
    user = "Alice"
    with pytest.raises(TypeError):
        get_user_age(user)


def test_authenticate_valid():
    assert authenticate("admin123") == True


def test_authenticate_invalid():
    assert authenticate("wrongpassword") == False


def test_calculate_expression_valid():
    assert calculate_expression("2 + 2") == 4


def test_calculate_expression_invalid():
    with pytest.raises(NameError):
        calculate_expression("x + y")


def test_calculate_expression_syntax_error():
    with pytest.raises(SyntaxError):
        calculate_expression("2 +")
