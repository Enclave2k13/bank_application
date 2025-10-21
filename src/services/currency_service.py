from typing import Dict
from typing import List

import requests

from src.config.log_config import setup_logger
from src.views.views_utils.data_loader import load_user_settings

logger = setup_logger("currency_service", "currency_service.log")

CBR_API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"


def get_currency_rates() -> List[Dict[str, float]]:
    """
    Получает курсы валют от ЦБ РФ.
    Возвращает список валют согласно пользовательским настройкам.
    """
    try:
        logger.debug("Запрос курсов валют от ЦБ РФ")

        # Получаем настройки пользователя
        settings = load_user_settings()
        user_currencies = settings.get("user_currencies", ["USD", "EUR"])

        # Запрос к API ЦБ РФ
        response = requests.get(CBR_API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        # Формируем список запрошенных валют
        currency_rates = []
        for currency_code in user_currencies:
            if currency_code in data["Valute"]:
                rate = round(data["Valute"][currency_code]["Value"], 2)
                currency_rates.append({"currency": currency_code, "rate": rate})
                logger.debug(f"Курс {currency_code}: {rate}")

        logger.info(f"Получены курсы {len(currency_rates)} валют")
        return currency_rates

    except requests.exceptions.RequestException as e:
        logger.error(f"Ошибка запроса к API ЦБ РФ: {e}")
        raise
    except KeyError as e:
        logger.error(f"Ошибка парсинга данных ЦБ РФ: {e}")
        raise
    except Exception as e:
        logger.error(f"Неожиданная ошибка в currency_service: {e}")
        raise
