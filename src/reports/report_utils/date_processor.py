import logging
import pandas as pd
from typing import Optional

from .date_range_calculator import parse_target_date, get_last_three_months_range
from .dataframe_filter import filter_transactions_by_date_range, filter_negative_amounts
from .weekday_extractor import extract_weekday_from_date

logger = logging.getLogger(__name__)


def prepare_date_filter(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """
    Основная функция подготовки данных по датам.
    Координирует работу всех модулей дат.

    Args:
        transactions: DataFrame с транзакциями
        date: Опциональная дата в формате 'DD.MM.YYYY'

    Returns:
        DataFrame с транзакциями за последние 3 месяца и добавленной колонкой дня недели
    """
    logger.info("Подготовка данных по датам")

    try:
        # 1. Парсим целевую дату
        target_date = parse_target_date(date)
        logger.debug(f"Целевая дата: {target_date}")

        # 2. Получаем диапазон за 3 месяца
        start_date, end_date = get_last_three_months_range(target_date)
        logger.debug(f"Диапазон: {start_date} - {end_date}")

        # 3. Фильтруем транзакции по дате
        filtered_transactions = filter_transactions_by_date_range(transactions, start_date, end_date)
        logger.debug(f"После фильтрации по дате: {len(filtered_transactions)} транзакций")

        # 4. Фильтруем только траты (отрицательные суммы)
        expenses_df = filter_negative_amounts(filtered_transactions)
        logger.debug(f"После фильтрации трат: {len(expenses_df)} транзакций")

        # 5. Добавляем день недели если есть данные
        if not expenses_df.empty:
            expenses_df = expenses_df.copy()
            expenses_df['weekday'] = extract_weekday_from_date(expenses_df['Дата операции'])
            logger.debug(f"Добавлены дни недели для {len(expenses_df)} транзакций")
        else:
            logger.warning("Нет данных о тратах за указанный период")

        logger.info(f"Подготовка данных завершена: {len(expenses_df)} транзакций с тратами")
        return expenses_df

    except Exception as e:
        logger.error(f"Ошибка при подготовке данных по датам: {e}")
        raise


def get_processing_summary(transactions: pd.DataFrame) -> dict:
    """
    Возвращает статистику по обработанным данным.

    Args:
        transactions: Обработанный DataFrame

    Returns:
        Словарь со статистикой
    """
    if transactions.empty:
        return {"total_transactions": 0, "weekdays_count": {}}

    summary = {
        "total_transactions": len(transactions),
        "weekdays_count": transactions['weekday'].value_counts().to_dict(),
        "total_spent": abs(transactions['Сумма операции'].sum())  # модуль суммы трат
    }

    logger.info(f"Статистика обработки: {summary}")
    return summary