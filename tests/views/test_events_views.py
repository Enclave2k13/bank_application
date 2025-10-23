from datetime import datetime
from unittest.mock import patch

import pandas as pd
import pytest

from src.views.events_views import get_events_page_data


@pytest.fixture
def sample_transactions():
    """Тестовые данные транзакций"""
    return pd.DataFrame(
        {
            "Дата операции": pd.to_datetime(["2024-01-01 10:00:00", "2024-01-15 14:30:00"]),
            "Сумма операции": [-1000, 50000],
            "Категория": ["Еда", "Зарплата"],
            "Валюта": ["RUB", "RUB"],
        }
    )


def test_get_events_page_data_success(sample_transactions):
    """Тест успешного получения данных страницы"""
    with (
        patch("src.views.events_views.load_transaction_data") as mock_load,
        patch("src.views.events_views.filter_data_by_period") as mock_filter,
        patch("src.views.events_views.calculate_expenses") as mock_expenses,
        patch("src.views.events_views.calculate_income") as mock_income,
        patch("src.views.events_views.get_currency_rates") as mock_currency,
        patch("src.views.events_views.get_stock_prices") as mock_stock,
    ):
        # Настройка моков
        mock_load.return_value = sample_transactions
        mock_filter.return_value = sample_transactions
        mock_expenses.return_value = {"total_amount": 1000, "main": []}
        mock_income.return_value = {"total_amount": 50000, "main": []}
        mock_currency.return_value = [{"currency": "USD", "rate": 75.5}]
        mock_stock.return_value = [{"stock": "AAPL", "price": 150.0}]

        result = get_events_page_data("15.01.2024", "M")

        # Проверяем структуру ответа
        assert "expenses" in result
        assert "income" in result
        assert "currency_rates" in result
        assert "stock_prices" in result
        # Проверяем что все сервисы были вызваны
        mock_load.assert_called_once()
        mock_filter.assert_called_once()
        mock_expenses.assert_called_once()
        mock_income.assert_called_once()
        mock_currency.assert_called_once()
        mock_stock.assert_called_once()


def test_get_events_page_data_empty_transactions():
    """Тест когда нет данных транзакций"""
    with (
        patch("src.views.events_views.load_transaction_data") as mock_load,
        patch("src.views.events_views.create_empty_response") as mock_empty,
    ):
        mock_load.return_value = pd.DataFrame()  # Пустые данные

        get_events_page_data("15.01.2024", "M")

        # Должен вернуться пустой ответ с внешними данными
        mock_empty.assert_called_once_with(with_external_data=True)


def test_get_events_page_data_empty_after_filter():
    """Тест когда после фильтрации нет данных"""
    with (
        patch("src.views.events_views.load_transaction_data") as mock_load,
        patch("src.views.events_views.filter_data_by_period") as mock_filter,
        patch("src.views.events_views.create_empty_response") as mock_empty,
    ):
        mock_load.return_value = pd.DataFrame({"test": [1]})  # Есть данные
        mock_filter.return_value = pd.DataFrame()  # После фильтрации пусто

        get_events_page_data("15.01.2024", "M")

        # Должен вернуться пустой ответ с внешними данными
        mock_empty.assert_called_once_with(with_external_data=True)


def test_get_events_page_data_exception():
    """Тест обработки исключений"""
    with (
        patch("src.views.events_views.load_transaction_data") as mock_load,
        patch("src.views.events_views.create_empty_response") as mock_empty,
    ):
        mock_load.side_effect = Exception("Test error")

        get_events_page_data("15.01.2024", "M")

        # При ошибке должен вернуться пустой ответ без внешних данных
        mock_empty.assert_called_once_with(with_external_data=False)
