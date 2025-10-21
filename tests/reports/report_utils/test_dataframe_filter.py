import pytest
import pandas as pd
from datetime import datetime
from src.reports.report_utils.dataframe_filter import filter_transactions_by_date_range, filter_negative_amounts


@pytest.fixture
def sample_transactions():
    return pd.DataFrame({
        'Дата операции': pd.to_datetime(['2021-10-15', '2021-11-20', '2021-12-25']),
        'Сумма операции': [-1000, -500, 2000],
        'Категория': ['Еда', 'Транспорт', 'Зарплата']
    })


# ===== TESTS FOR filter_transactions_by_date_range =====
def test_filter_by_date_range_positive(sample_transactions):
    """Тест: успешная фильтрация по диапазону"""
    start_date = datetime(2021, 11, 1)
    end_date = datetime(2021, 12, 31)

    result = filter_transactions_by_date_range(sample_transactions, start_date, end_date)

    assert len(result) == 2
    assert all(result['Категория'].isin(['Транспорт', 'Зарплата']))


def test_filter_by_date_range_empty_result(sample_transactions):
    """Тест: нет данных в диапазоне"""
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2022, 1, 31)

    result = filter_transactions_by_date_range(sample_transactions, start_date, end_date)

    assert len(result) == 0


def test_filter_by_date_range_missing_date_column():
    """Тест: отсутствует колонка с датой"""
    df = pd.DataFrame({'Сумма операции': [-1000]})

    with pytest.raises(ValueError, match="DataFrame должен содержать колонку 'Дата операции'"):
        filter_transactions_by_date_range(df, datetime(2021, 1, 1), datetime(2021, 12, 31))


# ===== TESTS FOR filter_negative_amounts =====
def test_filter_negative_amounts_positive(sample_transactions):
    """Тест: фильтрация отрицательных сумм"""
    result = filter_negative_amounts(sample_transactions)

    assert len(result) == 2
    assert all(result['Сумма операции'] < 0)
    assert 'Зарплата' not in result['Категория'].values


def test_filter_negative_amounts_empty():
    """Тест: пустой DataFrame"""
    empty_df = pd.DataFrame(columns=['Сумма операции'])

    result = filter_negative_amounts(empty_df)

    assert len(result) == 0


def test_filter_negative_amounts_missing_amount_column():
    """Тест: отсутствует колонка с суммой"""
    df = pd.DataFrame({'Дата операции': pd.to_datetime(['2021-12-01'])})

    with pytest.raises(ValueError, match="DataFrame должен содержать колонку 'Сумма операции'"):
        filter_negative_amounts(df)