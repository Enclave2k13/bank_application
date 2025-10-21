import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


def calculate_category_cashback(transactions: List[Dict[str, Any]]) -> Dict[str, float]:
    """Рассчитывает суммарный кешбэк по категориям (аналог financial_calculations.py)"""
    logger.info("Расчет кешбэка по категориям")

    def get_cashback_value(transaction: Dict[str, Any]) -> float:
        """Извлекает значение кешбэка из транзакции"""
        try:
            cashback_str = str(transaction.get('Кэшбэк', '0')).replace(',', '.')
            return float(cashback_str) if cashback_str else 0.0
        except (ValueError, TypeError) as e:
            logger.warning(f"Ошибка преобразования кешбэка: {transaction.get('Кэшбэк')}, ошибка: {e}")
            return 0.0

    cashback_by_category: Dict[str, float] = {}

    for transaction in transactions:
        category = transaction.get('Категория', 'Без категории')
        cashback = get_cashback_value(transaction)

        if cashback > 0:  # Учитываем только положительный кешбэк
            cashback_by_category[category] = cashback_by_category.get(category, 0.0) + cashback

    logger.info(f"Рассчитан кешбэк для {len(cashback_by_category)} категорий")
    return cashback_by_category