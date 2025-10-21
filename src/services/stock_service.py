import logging
from typing import Dict
from typing import List

import requests
import yfinance as yf

from src.views.views_utils.data_loader import load_user_settings

logger = logging.getLogger(__name__)


def get_stock_prices() -> List[Dict[str, float]]:
    """
    Получает цены акций из S&P 500 от yfinance library.
    Возвращает список акций согласно пользовательским настройкам.
    """
    try:
        logger.debug("Запрос цен акций от yfinance")

        # Получаем настройки пользователя
        settings = load_user_settings()
        user_stocks = settings.get("user_stocks", [])

        stock_prices = []

        for symbol in user_stocks:
            try:
                ticker = yf.Ticker(symbol)
                history = ticker.history(period="1d")

                if not history.empty:
                    current_price = round(history["Close"].iloc[-1], 2)

                    stock_prices.append({"stock": symbol, "price": current_price})
                    logger.debug(f"Акция {symbol}: {current_price}")

            except Exception as e:
                logger.warning(f"Ошибка получения акции {symbol}: {e}")
                continue

        logger.info(f"Получены цены {len(stock_prices)} акций")
        return stock_prices

    except Exception as e:
        logger.error(f"Ошибка в stock_service: {e}")
        raise
