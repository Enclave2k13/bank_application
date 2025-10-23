import pytest
from datetime import datetime
from src.services.service_utils.cashback_filter import filter_transactions_by_date


@pytest.fixture
def sample_transactions():
    """Тестовые транзакции с разными датами"""
    return [
        {'Дата операции': datetime(2021, 11, 15), 'Категория': 'Супермаркеты'},
        {'Дата операции': datetime(2021, 12, 20), 'Категория': 'Аптеки'},
        {'Дата операции': datetime(2021, 11, 25), 'Категория': 'Транспорт'},
    ]


def test_filter_by_date_positive(sample_transactions):
    """Позитивный тест: фильтрация по ноябрю 2021"""
    result = filter_transactions_by_date(sample_transactions, 2021, 11)

    assert len(result) == 2
    assert all(t['Категория'] in ['Супермаркеты', 'Транспорт'] for t in result)


def test_filter_by_date_negative(sample_transactions):
    """Негативный тест: нет данных за январь 2022"""
    result = filter_transactions_by_date(sample_transactions, 2022, 1)

    assert len(result) == 0


def test_filter_by_date_empty_input():
    """Тест с пустым списком транзакций"""
    result = filter_transactions_by_date([], 2021, 11)

    assert len(result) == 0