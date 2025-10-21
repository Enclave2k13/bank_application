from unittest.mock import MagicMock
from unittest.mock import patch

import pytest

from src.services.currency_service import get_currency_rates


@pytest.fixture
def mock_cbr_response():
    """Фикстура с mock-ответом от ЦБ РФ"""
    return {
        "Valute": {
            "USD": {"Value": 75.1234},
            "EUR": {"Value": 85.6789},
            "GBP": {"Value": 95.5555},
            "CNY": {"Value": 10.1234},
        }
    }


@pytest.fixture
def mock_user_settings():
    """Фикстура с mock-настройками пользователя"""
    return {"user_currencies": ["USD", "EUR", "GBP"], "user_stocks": ["AAPL", "MSFT"]}


@patch("src.services.currency_service.requests.get")
@patch("src.services.currency_service.load_user_settings")
def test_get_currency_rates_success(mock_load_settings, mock_requests_get, mock_user_settings, mock_cbr_response):
    """Позитивный тест: успешное получение курсов валют"""
    # Настраиваем моки
    mock_load_settings.return_value = mock_user_settings

    mock_response = MagicMock()
    mock_response.json.return_value = mock_cbr_response
    mock_response.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response

    result = get_currency_rates()

    assert len(result) == 3
    assert {"currency": "USD", "rate": 75.12} in result
    assert {"currency": "EUR", "rate": 85.68} in result
    assert {"currency": "GBP", "rate": 95.56} in result

    mock_requests_get.assert_called_once()


@patch("src.services.currency_service.requests.get")
@patch("src.services.currency_service.load_user_settings")
def test_get_currency_rates_request_error(mock_load_settings, mock_requests_get, mock_user_settings):
    """Тестируем ошибку запроса"""
    # Настраиваем моки
    mock_load_settings.return_value = mock_user_settings
    mock_requests_get.side_effect = Exception("Network error")

    with pytest.raises(Exception, match="Network error"):
        get_currency_rates()


@patch("src.services.currency_service.requests.get")
@patch("src.services.currency_service.load_user_settings")
def test_get_currency_rates_currency_not_found(
    mock_load_settings, mock_requests_get, mock_user_settings, mock_cbr_response
):
    """Тестируем отсутствие валюты из настроек в ответе"""
    # Настраиваем моки - убираем GBP из ответа
    modified_response = mock_cbr_response.copy()
    del modified_response["Valute"]["GBP"]

    mock_load_settings.return_value = mock_user_settings

    mock_response = MagicMock()
    mock_response.json.return_value = modified_response
    mock_response.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response

    result = get_currency_rates()

    assert len(result) == 2
    assert {"currency": "USD", "rate": 75.12} in result
    assert {"currency": "EUR", "rate": 85.68} in result
