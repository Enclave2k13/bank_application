from unittest.mock import mock_open
from unittest.mock import patch

import pandas as pd
import pytest

from src.views.views_utils.data_loader import load_transaction_data
from src.views.views_utils.data_loader import load_user_settings


def test_load_transaction_data_success():
    """Тест успешной загрузки транзакций"""
    # Создаем простые тестовые данные
    mock_data = pd.DataFrame(
        {
            "Дата операции": ["01.01.2024 10:00:00", "15.01.2024 14:30:00"],
            "Сумма операции": [1000, -500],
            "Валюта": ["RUB", "RUB"],
            "Категория": ["Доход", "Расход"],
        }
    )

    with (
        patch("pandas.read_excel") as mock_read_excel,
        patch("pathlib.Path.exists", return_value=True),
        patch("src.views.views_utils.data_loader.logger") as mock_logger,
    ):
        mock_read_excel.return_value = mock_data

        result = load_transaction_data()

        # Проверяем что данные загружены и даты преобразованы
        assert len(result) == 2
        assert pd.api.types.is_datetime64_any_dtype(result["Дата операции"])
        mock_logger.info.assert_called()


def test_load_transaction_data_file_not_found():
    """Тест когда файл не найден"""
    with (
        patch("pathlib.Path.exists", return_value=False),
        patch("src.views.views_utils.data_loader.logger") as mock_logger,
    ):
        with pytest.raises(FileNotFoundError):
            load_transaction_data()

        mock_logger.error.assert_called()


def test_load_user_settings_success():
    """Тест успешной загрузки настроек"""
    mock_settings = {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "GOOGL"]}

    with (
        patch(
            "builtins.open",
            mock_open(read_data='{"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "GOOGL"]}'),
        ),
        patch("pathlib.Path.exists", return_value=True),
        patch("src.views.views_utils.data_loader.logger") as mock_logger,
    ):
        result = load_user_settings()

        assert result == mock_settings
        mock_logger.info.assert_called()


def test_load_user_settings_file_not_found():
    """Тест когда файл настроек не найден"""
    with (
        patch("pathlib.Path.exists", return_value=False),
        patch("src.views.views_utils.data_loader.logger") as mock_logger,
    ):
        result = load_user_settings()

        # Должны вернуться настройки по умолчанию
        assert result == {"user_currencies": [], "user_stocks": []}
        mock_logger.warning.assert_called()
