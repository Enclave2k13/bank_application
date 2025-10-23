import logging
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)


def filter_transactions_by_date_range(
        transactions: pd.DataFrame,
        start_date: datetime,
        end_date: datetime
) -> pd.DataFrame:
    """
    Фильтрует транзакции по диапазону дат.

    Args:
        transactions: DataFrame с транзакциями
        start_date: Начальная дата диапазона
        end_date: Конечная дата диапазона

    Returns:
        Отфильтрованный DataFrame

    Raises:
        ValueError: Если отсутствует колонка с датой
    """
    logger.info(f"Фильтрация транзакций от {start_date.strftime('%d.%m.%Y')} до {end_date.strftime('%d.%m.%Y')}")

    if transactions.empty:
        logger.warning("Передан пустой DataFrame")
        return transactions

    # Проверяем наличие колонки с датой
    if 'Дата операции' not in transactions.columns:
        logger.error("В DataFrame отсутствует колонка 'Дата операции'")
        raise ValueError("DataFrame должен содержать колонку 'Дата операции'")

    # Конвертируем даты в pandas Timestamp для сравнения
    start_ts = pd.Timestamp(start_date)
    end_ts = pd.Timestamp(end_date)

    # Фильтруем транзакции по диапазону дат
    mask = (transactions['Дата операции'] >= start_ts) & (transactions['Дата операции'] <= end_ts)
    filtered_df = transactions[mask].copy()

    logger.info(f"Отфильтровано {len(filtered_df)} транзакций из {len(transactions)}")
    return filtered_df


def filter_negative_amounts(transactions: pd.DataFrame) -> pd.DataFrame:
    """
    Фильтрует только траты (отрицательные суммы).

    Args:
        transactions: DataFrame с транзакциями

    Returns:
        DataFrame только с тратами
    """
    logger.info("Фильтрация трат (отрицательных сумм)")

    if transactions.empty:
        return transactions

    # Проверяем наличие колонки с суммой
    if 'Сумма операции' not in transactions.columns:
        logger.error("В DataFrame отсутствует колонка 'Сумма операции'")
        raise ValueError("DataFrame должен содержать колонку 'Сумма операции'")

    # Фильтруем только отрицательные суммы (траты)
    expenses_df = transactions[transactions['Сумма операции'] < 0].copy()

    logger.info(f"Найдено {len(expenses_df)} транзакций с тратами")
    return expenses_df