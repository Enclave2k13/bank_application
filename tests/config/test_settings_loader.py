from unittest.mock import mock_open
from unittest.mock import patch

import pytest

from src.config.settings_loader import load_user_settings


def test_load_user_settings_success():
    """Тест успешной загрузки настроек из файла"""
    mock_settings = {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "GOOGL"]}

    with (
        patch(
            "builtins.open",
            mock_open(read_data='{"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "GOOGL"]}'),
        ),
        patch("src.config.settings_loader.logger") as mock_logger,
    ):
        result = load_user_settings()

        assert result == mock_settings
        mock_logger.debug.assert_called_once()


def test_load_user_settings_file_not_found():
    """Тест когда файл настроек не найден"""
    with (
        patch("builtins.open", side_effect=FileNotFoundError()),
        patch("src.config.settings_loader.logger") as mock_logger,
    ):
        result = load_user_settings()

        # Проверяем что возвращаются настройки по умолчанию
        assert result == {
            "user_currencies": ["USD", "EUR"],
            "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"],
        }
        mock_logger.warning.assert_called_once()


def test_load_user_settings_json_error():
    """Тест ошибки парсинга JSON"""
    with (
        patch("builtins.open", mock_open(read_data="invalid json")),
        patch("src.config.settings_loader.logger") as mock_logger,
    ):
        with pytest.raises(Exception):
            load_user_settings()

        mock_logger.error.assert_called_once()
