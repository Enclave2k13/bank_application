import pytest
import json
from src.services.service_utils.cashback_analyzer import analyze_cashback_categories


@pytest.fixture
def mock_transactions():
    """Мок транзакций для анализа"""
    return [
        {'Дата операции': '15.11.2021 10:00:00', 'Категория': 'Супермаркеты', 'Кэшбэк': '50'},
        {'Дата операции': '20.11.2021 14:00:00', 'Категория': 'Аптеки', 'Кэшбэк': '25'},
    ]


def test_analyze_cashback_positive(mock_transactions):
    """Позитивный тест: успешный анализ и JSON вывод"""
    result = analyze_cashback_categories(mock_transactions, 2021, 11)

    data = json.loads(result)
    assert 'Супермаркеты' in data
    assert 'Аптеки' in data
    assert data['Супермаркеты'] == 50.0


def test_analyze_cashback_negative():
    """Негативный тест: нет данных за период"""
    result = analyze_cashback_categories([], 2022, 1)

    data = json.loads(result)
    assert data == {}  # пустой JSON


def test_analyze_cashback_sorted():
    """Тест сортировки по убыванию кешбэка"""
    transactions = [
        {'Дата операции': '15.11.2021 10:00:00', 'Категория': 'A', 'Кэшбэк': '10'},
        {'Дата операции': '16.11.2021 10:00:00', 'Категория': 'B', 'Кэшбэк': '30'},
        {'Дата операции': '17.11.2021 10:00:00', 'Категория': 'C', 'Кэшбэк': '20'},
    ]

    result = analyze_cashback_categories(transactions, 2021, 11)
    data = json.loads(result)

    categories = list(data.keys())
    assert categories == ['B', 'C', 'A']  # отсортировано по убыванию