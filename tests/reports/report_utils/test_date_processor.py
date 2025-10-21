import pytest
import pandas as pd
from datetime import datetime
from src.reports.report_utils.date_processor import prepare_date_filter, get_processing_summary


@pytest.fixture
def sample_transactions():
    return pd.DataFrame({
        'Дата операции': pd.to_datetime(['2021-11-15', '2021-12-20', '2021-12-25']),
        'Сумма операции': [-1000, -500, 2000],
        'Категория': ['Еда', 'Транспорт', 'Зарплата']
    })


@pytest.fixture
def recent_transactions():
    """Транзакции за последние 3 месяца от текущей даты"""
    today = datetime.now()
    return pd.DataFrame({
        'Дата операции': pd.to_datetime([
            (today.replace(day=15) - pd.DateOffset(months=1)),  # месяц назад
            (today.replace(day=20) - pd.DateOffset(months=2)),  # 2 месяца назад
            today.replace(day=10)  # текущий месяц
        ]),
        'Сумма операции': [-1000, -500, -800],
        'Категория': ['Еда', 'Транспорт', 'Кафе']
    })


# ===== TESTS FOR prepare_date_filter =====
def test_prepare_date_filter_positive(sample_transactions):
    """Тест: успешная подготовка данных с указанной датой"""
    result = prepare_date_filter(sample_transactions, "25.12.2021")

    assert isinstance(result, pd.DataFrame)
    assert 'weekday' in result.columns
    assert all(result['Сумма операции'] < 0)
    assert len(result) == 2  # только траты


def test_prepare_date_filter_empty():
    """Тест: пустые входные данные"""
    empty_df = pd.DataFrame()

    result = prepare_date_filter(empty_df, "25.12.2021")

    assert len(result) == 0
    assert 'weekday' not in result.columns


def test_prepare_date_filter_no_date(recent_transactions):
    """Тест: без указания даты (используется текущая)"""
    result = prepare_date_filter(recent_transactions)

    assert isinstance(result, pd.DataFrame)
    # Проверяем только если есть данные (могут не быть если текущая дата вне диапазона)
    if not result.empty:
        assert 'weekday' in result.columns


# ===== TESTS FOR get_processing_summary =====
def test_get_processing_summary_positive(sample_transactions):
    """Тест: статистика обработки"""
    processed_data = prepare_date_filter(sample_transactions, "25.12.2021")
    summary = get_processing_summary(processed_data)

    assert summary['total_transactions'] == 2
    assert 'weekdays_count' in summary
    assert 'total_spent' in summary


def test_get_processing_summary_empty():
    """Тест: статистика для пустых данных"""
    empty_df = pd.DataFrame()
    summary = get_processing_summary(empty_df)

    assert summary['total_transactions'] == 0
    assert summary['weekdays_count'] == {}


def test_get_processing_summary_weekday_counts(sample_transactions):
    """Тест: подсчет дней недели в статистике"""
    processed_data = prepare_date_filter(sample_transactions, "25.12.2021")
    summary = get_processing_summary(processed_data)

    assert isinstance(summary['weekdays_count'], dict)
    assert len(summary['weekdays_count']) > 0