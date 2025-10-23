from typing import Any
from typing import Dict

from src.config.log_config import setup_logger

logger = setup_logger("response_builder", "response_builder.log")


def create_empty_response(with_external_data: bool = False) -> Dict[str, Any]:
    """Создает пустой response, опционально с внешними данными."""
    logger.debug("Создание пустого ответа")

    empty_response = {
        "expenses": {"total_amount": 0, "main": [], "transfers_and_cash": []},
        "income": {"total_amount": 0, "main": []},
        "currency_rates": [],
        "stock_prices": [],
    }

    if with_external_data:
        from src.services.currency_service import get_currency_rates
        from src.services.stock_service import get_stock_prices

        empty_response["currency_rates"] = get_currency_rates()
        empty_response["stock_prices"] = get_stock_prices()

    logger.info("Пустой ответ создан")
    return empty_response
