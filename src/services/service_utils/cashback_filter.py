import logging
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def filter_transactions_by_date(
        data: List[Dict[str, Any]],
        year: int,
        month: int
) -> List[Dict[str, Any]]:
    """Фильтрует транзакции по году и месяцу."""
    logger.info(f"Фильтрация транзакций за {month}.{year}")

    def is_target_month(transaction: Dict[str, Any]) -> bool:
        try:
            date_value = transaction.get('Дата операции', '')

            # Если дата уже в формате Timestamp (из pandas)
            if hasattr(date_value, 'year') and hasattr(date_value, 'month'):
                return date_value.year == year and date_value.month == month

            # Если дата в строковом формате
            date_str = str(date_value)
            operation_date = datetime.strptime(date_str, '%d.%m.%Y %H:%M:%S')
            return operation_date.year == year and operation_date.month == month

        except (ValueError, TypeError) as e:
            logger.warning(f"Ошибка парсинга даты: {date_value}, ошибка: {e}")
            return False

    filtered_data = list(filter(is_target_month, data))
    logger.info(f"Найдено {len(filtered_data)} транзакций за указанный период")
    return filtered_data