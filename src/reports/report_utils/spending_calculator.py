import logging
import pandas as pd
from typing import Dict, Any

logger = logging.getLogger(__name__)


def calculate_avg_spending_by_weekday(transactions: pd.DataFrame) -> Dict[str, float]:
    """
    Рассчитывает средние траты по дням недели.

    Args:
        transactions: DataFrame с транзакциями и колонкой 'weekday'

    Returns:
        Словарь {день_недели: средняя_сумма_трат}

    Raises:
        ValueError: Если отсутствуют необходимые колонки
    """
    logger.info("Расчет средних трат по дням недели")

    if transactions.empty:
        logger.warning("Передан пустой DataFrame")
        return {}

    # Проверяем наличие необходимых колонок
    required_columns = ['Сумма операции', 'weekday']
    missing_columns = [col for col in required_columns if col not in transactions.columns]

    if missing_columns:
        logger.error(f"Отсутствуют колонки: {missing_columns}")
        raise ValueError(f"DataFrame должен содержать колонки: {required_columns}")

    try:
        # Группируем по дням недели и считаем средние траты
        # Берем модуль суммы, так как траты отрицательные
        avg_spending = (
            transactions.groupby('weekday')['Сумма операции']
            .apply(lambda x: abs(x).mean())  # Модуль и среднее
        )

        # Конвертируем numpy типы в стандартные Python типы для JSON сериализации
        avg_spending_dict = {
            str(key): round(float(value), 2)  # Явно конвертируем в float и округляем
            for key, value in avg_spending.to_dict().items()
        }

        logger.info(f"Рассчитаны средние траты для {len(avg_spending_dict)} дней недели")
        logger.debug(f"Результат: {avg_spending_dict}")

        return avg_spending_dict

    except Exception as e:
        logger.error(f"Ошибка при расчете средних трат: {e}")
        raise


def ensure_all_weekdays_represented(spending_dict: Dict[str, float]) -> Dict[str, float]:
    """
    Гарантирует, что в результате будут все дни недели.
    Если какого-то дня нет - добавляет его со значением 0.

    Args:
        spending_dict: Словарь с тратами по дням недели

    Returns:
        Словарь со всеми днями недели
    """
    all_weekdays = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']

    # Создаем копию чтобы не изменять оригинал
    result = spending_dict.copy()

    # Добавляем отсутствующие дни со значением 0
    for day in all_weekdays:
        if day not in result:
            result[day] = 0.0

    logger.debug(f"Добавлены отсутствующие дни недели. Итог: {len(result)} дней")
    return result


def calculate_total_spending_stats(transactions: pd.DataFrame) -> Dict[str, Any]:
    """
    Рассчитывает общую статистику по тратам.

    Args:
        transactions: DataFrame с транзакциями

    Returns:
        Словарь с общей статистикой
    """
    logger.info("Расчет общей статистики трат")

    if transactions.empty:
        return {
            'total_spent': 0.0,
            'avg_daily_spent': 0.0,
            'transaction_count': 0
        }

    # Явно конвертируем numpy типы в Python типы
    total_spent = round(float(abs(transactions['Сумма операции'].sum())), 2)
    transaction_count = int(len(transactions))
    avg_daily_spent = round(float(total_spent / transaction_count), 2) if transaction_count > 0 else 0.0

    stats = {
        'total_spent': total_spent,
        'avg_daily_spent': avg_daily_spent,
        'transaction_count': transaction_count
    }

    logger.info(f"Статистика трат: {stats}")
    return stats