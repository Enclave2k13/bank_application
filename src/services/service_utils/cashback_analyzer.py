import json
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def analyze_cashback_categories(
        data: List[Dict[str, Any]],
        year: int,
        month: int
) -> str:
    """Основная логика анализа (аналог response_builder.py)"""
    logger.info(f"Запуск анализа кешбэка за {month}.{year}")

    try:
        # Используем утилиты из того же пакета
        from .cashback_filter import filter_transactions_by_date
        from .cashback_calculator import calculate_category_cashback

        # 1. Фильтрация данных по дате
        filtered_data = filter_transactions_by_date(data, year, month)

        if not filtered_data:
            logger.warning("Нет данных за указанный период")
            return json.dumps({})

        # 2. Расчет кешбэка по категориям
        cashback_analysis = calculate_category_cashback(filtered_data)

        # 3. Сортировка по убыванию кешбэка
        sorted_analysis = dict(
            sorted(cashback_analysis.items(), key=lambda x: x[1], reverse=True)
        )

        result_json = json.dumps(sorted_analysis, ensure_ascii=False, indent=4)
        logger.info("Анализ кешбэка успешно завершен")

        return result_json

    except Exception as e:
        logger.error(f"Ошибка при анализе кешбэка: {e}")
        return json.dumps({"error": str(e)})