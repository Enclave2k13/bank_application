from datetime import datetime

import pandas as pd
import pytest

from src.views.views_utils.data_filter import filter_data_by_period


@pytest.fixture
def sample_data():
    """Упрощенные тестовые данные"""
    return pd.DataFrame(
        {
            "Дата операции": pd.to_datetime(["2024-01-01", "2024-01-15", "2024-02-01", "2024-02-15", "2024-03-01"]),
            "Сумма": [100, 200, 300, 400, 500],
        }
    )


def test_filter_data_by_period_month(sample_data):
    """Тест фильтрации по месяцу"""
    target_date = datetime(2024, 2, 20)

    result = filter_data_by_period(sample_data, target_date, "M")

    # Должны остаться только записи за февраль 2024
    expected_dates = ["2024-02-01", "2024-02-15"]
    result_dates = result["Дата операции"].dt.strftime("%Y-%m-%d").tolist()

    assert result_dates == expected_dates


def test_filter_data_by_period_week(sample_data):
    """Тест фильтрации по неделе"""
    target_date = datetime(2024, 1, 18)  # Четверг

    result = filter_data_by_period(sample_data, target_date, "W")

    # Должны остаться записи с понедельника 15.01 по четверг 18.01
    expected_dates = ["2024-01-15"]
    result_dates = result["Дата операции"].dt.strftime("%Y-%m-%d").tolist()

    assert result_dates == expected_dates


def test_filter_data_by_period_empty_data():
    """Тест с пустыми данными"""
    empty_df = pd.DataFrame(columns=["Дата операции", "Сумма"])
    target_date = datetime(2024, 1, 1)

    result = filter_data_by_period(empty_df, target_date, "M")

    assert result.empty


def test_filter_data_by_period_invalid_period(sample_data):
    """Тест с неизвестным периодом"""
    target_date = datetime(2024, 1, 1)

    with pytest.raises(ValueError, match="Неизвестный период"):
        filter_data_by_period(sample_data, target_date, "INVALID")
