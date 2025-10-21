from typing import Any
from typing import Dict

import pandas as pd

from src.config.log_config import setup_logger

logger = setup_logger("financial_calculations", "financial_calculations.log")


def calculate_expenses(df: pd.DataFrame) -> dict:
    """Рассчитывает данные по расходам согласно заданию."""
    try:
        logger.debug("Расчет расходов")

        # Фильтруем расходы и делаем сумму положительной
        expenses_df = df[df["Сумма операции"] < 0].copy()
        expenses_df["Сумма операции"] = expenses_df["Сумма операции"].abs().round().astype(int)

        total_amount = expenses_df["Сумма операции"].sum()

        # Основные категории (топ-7 + остальное)
        main_categories = expenses_df.groupby("Категория")["Сумма операции"].sum()
        main_categories = main_categories.sort_values(ascending=False)

        main_expenses = []
        if len(main_categories) > 7:
            # Берем топ-6 категорий и остальное
            top_categories = main_categories.head(6)
            other_amount = main_categories[6:].sum()

            for category, amount in top_categories.items():
                main_expenses.append({"category": category, "amount": int(amount)})

            if other_amount > 0:
                main_expenses.append({"category": "Остальное", "amount": int(other_amount)})
        else:
            # Показываем все категории (7 или меньше)
            for category, amount in main_categories.items():
                main_expenses.append({"category": category, "amount": int(amount)})

        # Переводы и наличные (отдельно)
        transfers_cash_df = expenses_df[expenses_df["Категория"].isin(["Переводы", "Наличные"])]
        transfers_cash = transfers_cash_df.groupby("Категория")["Сумма операции"].sum()
        transfers_cash = transfers_cash.sort_values(ascending=False)

        transfers_cash_list = []
        for category, amount in transfers_cash.items():
            transfers_cash_list.append({"category": category, "amount": int(amount)})

        logger.info(f"Расходы рассчитаны: {len(main_expenses)} основных категорий")
        return {
            "total_amount": int(total_amount),
            "main": main_expenses,
            "transfers_and_cash": transfers_cash_list,
        }

    except Exception as e:
        logger.error(f"Ошибка расчета расходов: {e}")
        return {"total_amount": 0, "main": [], "transfers_and_cash": []}


def calculate_income(df: pd.DataFrame) -> dict:
    """Рассчитывает данные по доходам согласно заданию."""
    try:
        logger.debug("Расчет доходов")

        income_df = df[df["Сумма операции"] > 0].copy()
        income_df["Сумма операции"] = income_df["Сумма операции"].round().astype(int)

        total_amount = income_df["Сумма операции"].sum()

        # Основные категории доходов
        main_categories = income_df.groupby("Категория")["Сумма операции"].sum()
        main_categories = main_categories.sort_values(ascending=False)

        main_income = []
        for category, amount in main_categories.items():
            main_income.append({"category": category, "amount": int(amount)})

        logger.info(f"Доходы рассчитаны: {len(main_income)} категорий")
        return {"total_amount": int(total_amount), "main": main_income}

    except Exception as e:
        logger.error(f"Ошибка расчета доходов: {e}")
        return {"total_amount": 0, "main": []}
