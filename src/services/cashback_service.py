import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def get_profitable_cashback_categories(
        data: List[Dict[str, Any]],
        year: int,
        month: int
) -> str:
    """
    ГЛАВНЫЙ метод сервиса (аналог events_views.py)
    """
    logger.info(f"Сервис: анализ выгодных категорий кешбэка за {month}.{year}")

    from .service_utils.cashback_analyzer import analyze_cashback_categories

    return analyze_cashback_categories(data, year, month)