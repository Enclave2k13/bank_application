from unittest.mock import Mock
from unittest.mock import patch

import pandas as pd
import pytest

from src.services.stock_service import get_stock_prices


@pytest.fixture
def mock_user_settings():
    """Фикстура с настройками пользователя"""
    return {"user_stocks": ["AAPL", "GOOGL", "TSLA"]}


@pytest.fixture
def mock_stock_data():
    """Фикстура с данными акций"""
    data = {"Close": [150.0, 152.5, 151.8]}
    df = pd.DataFrame(data)
    return df


def test_get_stock_prices_success(mock_user_settings, mock_stock_data):
    """Позитивный тест: успешное получение цен акций"""
    with (
        patch("src.services.stock_service.load_user_settings") as mock_load_settings,
        patch("src.services.stock_service.yf.Ticker") as mock_ticker,
    ):
        mock_load_settings.return_value = mock_user_settings

        mock_ticker_instance = Mock()
        mock_ticker_instance.history.return_value = mock_stock_data
        mock_ticker.return_value = mock_ticker_instance

        result = get_stock_prices()

        assert len(result) == 3
        assert result[0]["stock"] == "AAPL"
        assert result[1]["stock"] == "GOOGL"
        assert result[2]["stock"] == "TSLA"
        assert all(isinstance(item["price"], float) for item in result)
        assert result[0]["price"] == 151.8


def test_get_stock_prices_empty_stocks():
    """Тест с пустым списком акций пользователя"""
    with patch("src.services.stock_service.load_user_settings") as mock_load_settings:
        mock_load_settings.return_value = {"user_stocks": []}

        result = get_stock_prices()

        assert result == []


def test_get_stock_prices_with_errors(mock_user_settings):
    """Тест обработки ошибок при получении отдельных акций"""
    with (
        patch("src.services.stock_service.load_user_settings") as mock_load_settings,
        patch("src.services.stock_service.yf.Ticker") as mock_ticker,
        patch("src.services.stock_service.logger") as mock_logger,
    ):

        mock_load_settings.return_value = mock_user_settings

        def ticker_side_effect(symbol):
            if symbol == "AAPL":  # Одна акция с ошибкой
                raise Exception("API error for AAPL")
            else:
                # Создаем нормальные данные для остальных акций
                mock_ticker_instance = Mock()
                data = {"Close": [100.0, 102.0, 101.5]}
                df = pd.DataFrame(data)
                mock_ticker_instance.history.return_value = df
                return mock_ticker_instance

        mock_ticker.side_effect = ticker_side_effect

        result = get_stock_prices()

        assert len(result) == 2
        assert "AAPL" not in [item["stock"] for item in result]
        mock_logger.warning.assert_called()
