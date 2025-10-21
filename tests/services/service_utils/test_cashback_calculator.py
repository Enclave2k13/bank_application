import pytest
from src.services.service_utils.cashback_calculator import calculate_category_cashback


@pytest.fixture
def transactions_with_cashback():
    """Транзакции с кешбэком"""
    return [
        {'Категория': 'Супермаркеты', 'Кэшбэк': '50'},
        {'Категория': 'Супермаркеты', 'Кэшбэк': '30'},
        {'Категория': 'Аптеки', 'Кэшбэк': '25'},
        {'Категория': 'Транспорт', 'Кэшбэк': '0'},  # без кешбэка
    ]


def test_calculate_cashback_positive(transactions_with_cashback):
    """Позитивный тест: правильный расчет по категориям"""
    result = calculate_category_cashback(transactions_with_cashback)

    assert result['Супермаркеты'] == 80.0
    assert result['Аптеки'] == 25.0
    assert 'Транспорт' not in result  # кешбэк = 0


def test_calculate_cashback_negative():
    """Негативный тест: транзакции без кешбэка"""
    transactions = [
        {'Категория': 'Еда', 'Кэшбэк': '0'},
        {'Категория': 'Развлечения', 'Кэшбэк': ''},
    ]

    result = calculate_category_cashback(transactions)

    assert result == {}  # пустой результат


def test_calculate_cashback_invalid_data():
    """Тест с некорректными данными"""
    transactions = [
        {'Категория': 'Тест', 'Кэшбэк': 'не число'},
        {'Категория': 'Тест2'},  # нет поля Кэшбэк
    ]

    result = calculate_category_cashback(transactions)

    assert result == {}  # ошибки обработаны, результат пустой