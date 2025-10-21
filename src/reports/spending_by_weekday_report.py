import logging
import pandas as pd
from typing import Optional

from .report_utils.date_processor import prepare_date_filter
from .report_utils.spending_calculator import (
    calculate_avg_spending_by_weekday,
    ensure_all_weekdays_represented,
    calculate_total_spending_stats
)
from .report_utils.report_formatter import format_complete_report

logger = logging.getLogger(__name__)


def spending_by_weekday(transactions: pd.DataFrame, date: Optional[str] = None) -> str:
    """
    Основная функция отчета: средние траты по дням недели за последние 3 месяца.

    Args:
        transactions: DataFrame с транзакциями
        date: Опциональная дата в формате 'DD.MM.YYYY'. Если не указана - текущая дата.

    Returns:
        JSON строка с отчетом о средних тратах по дням недели

    Raises:
        ValueError: Если передан некорректный DataFrame
    """
    logger.info(f"Запуск отчета 'Траты по дням недели'. Дата: {date or 'текущая'}")

    try:
        # Валидация входных данных
        if transactions is None or transactions.empty:
            logger.warning("Передан пустой DataFrame")
            return format_complete_report({})

        if not isinstance(transactions, pd.DataFrame):
            logger.error("Передан не DataFrame")
            raise ValueError("transactions должен быть pandas DataFrame")

        # 1. Подготовка данных: фильтрация по дате и извлечение дней недели
        logger.info("Этап 1: Подготовка данных по датам")
        processed_data = prepare_date_filter(transactions, date)

        if processed_data.empty:
            logger.warning("Нет данных о тратах за указанный период")
            return format_complete_report({})

        # 2. Расчет средних трат по дням недели
        logger.info("Этап 2: Расчет средних трат")
        avg_spending = calculate_avg_spending_by_weekday(processed_data)

        # 3. Гарантируем наличие всех дней недели
        logger.info("Этап 3: Формирование полного набора дней недели")
        complete_spending = ensure_all_weekdays_represented(avg_spending)

        # 4. Расчет общей статистики
        logger.info("Этап 4: Расчет общей статистики")
        stats = calculate_total_spending_stats(processed_data)

        # 5. Форматирование результата в JSON
        logger.info("Этап 5: Форматирование отчета")
        result = format_complete_report(complete_spending, stats)

        logger.info("Отчет 'Траты по дням недели' успешно сформирован")
        return result

    except Exception as e:
        logger.error(f"Ошибка при формировании отчета: {e}")
        return format_complete_report({"error": f"Ошибка формирования отчета: {str(e)}"})


def get_report_info() -> dict:
    """
    Возвращает информацию об отчете.

    Returns:
        Словарь с метаинформацией об отчете
    """
    return {
        "name": "Траты по дням недели",
        "description": "Средние траты по дням недели за последние 3 месяца",
        "version": "1.0",
        "parameters": {
            "date": "Опциональная дата в формате DD.MM.YYYY"
        }
    }