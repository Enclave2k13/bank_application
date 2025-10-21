from unittest.mock import patch

from src.views.views_utils.response_builder import create_empty_response


def test_create_empty_response_basic():
    """Тест создания базового пустого ответа"""
    result = create_empty_response()

    expected = {
        "expenses": {"total_amount": 0, "main": [], "transfers_and_cash": []},
        "income": {"total_amount": 0, "main": []},
        "currency_rates": [],
        "stock_prices": [],
    }

    assert result == expected


def test_create_empty_response_with_external_data():
    """Тест создания ответа с внешними данными"""
    mock_currency_rates = [{"currency": "USD", "rate": 75.5}]
    mock_stock_prices = [{"stock": "AAPL", "price": 150.0}]

    with (
        patch("src.services.currency_service.get_currency_rates") as mock_currency,
        patch("src.services.stock_service.get_stock_prices") as mock_stock,
    ):
        mock_currency.return_value = mock_currency_rates
        mock_stock.return_value = mock_stock_prices

        result = create_empty_response(with_external_data=True)

        assert result["currency_rates"] == mock_currency_rates
        assert result["stock_prices"] == mock_stock_prices
        assert result["expenses"]["total_amount"] == 0
        assert result["income"]["total_amount"] == 0


def test_create_empty_response_logging():
    """Тест логирования при создании ответа"""
    with patch("src.views.views_utils.response_builder.logger") as mock_logger:
        result = create_empty_response()

        # Проверяем что логирование вызвалось
        mock_logger.debug.assert_called_once()
        mock_logger.info.assert_called_once()
