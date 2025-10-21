from datetime import datetime

from config.log_config import setup_logger
from src.services.currency_service import get_currency_rates
from src.services.stock_service import get_stock_prices
from src.views.views_utils import calculate_expenses
from src.views.views_utils import calculate_income
from src.views.views_utils import create_empty_response
from src.views.views_utils import filter_data_by_period
from src.views.views_utils import load_transaction_data

logger = setup_logger("views", "views.log")


def get_events_page_data(date_str: str, period: str = "M") -> dict:
    """
    Основной метод для страницы событий.
    """
    try:
        # 1. Получаем сырые данные
        transactions_df = load_transaction_data()

        logger.debug(f"Загружено записей: {len(transactions_df)}")
        logger.debug(f"Колонки: {transactions_df.columns.tolist()}")

        if transactions_df.empty:
            logger.warning("Нет данных транзакций")
            return create_empty_response(with_external_data=True)

        # 2. Вся бизнес-логика здесь
        target_date = datetime.strptime(date_str, "%d.%m.%Y")
        filtered_df = filter_data_by_period(transactions_df, target_date, period)

        logger.debug(f"После фильтрации: {len(filtered_df)} записей")

        # Если после фильтрации нет данных
        if filtered_df.empty:
            logger.info(f"Нет данных за период {period} на дату {date_str}")
            currency_rates = get_currency_rates()
            stock_prices = get_stock_prices()
            return create_empty_response(with_external_data=True)

        expenses = calculate_expenses(filtered_df)
        income = calculate_income(filtered_df)

        # 3. Внешние сервисы
        currency_rates = get_currency_rates()
        stock_prices = get_stock_prices()

        return {
            "expenses": expenses,
            "income": income,
            "currency_rates": currency_rates,
            "stock_prices": stock_prices,
        }

    except Exception as e:
        logger.error(f"Ошибка получения данных: {e}")
        return create_empty_response(with_external_data=False)
