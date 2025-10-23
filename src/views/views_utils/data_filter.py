from datetime import datetime

import pandas as pd

from src.config.log_config import setup_logger

logger = setup_logger("data_filter", "data_filter.log")


def filter_data_by_period(df: pd.DataFrame, target_date: datetime, period: str = "M") -> pd.DataFrame:
    """Фильтрует данные по указанному периоду согласно заданию."""
    logger.debug(f"Фильтрация данных: дата={target_date}, период={period}")

    if df.empty:
        return df

        # Работаем только с датами (без времени)
    target_dt = pd.Timestamp(target_date).normalize()

    if period == "W":
        # Неделя: с понедельника по указанную дату
        start_date = target_dt - pd.Timedelta(days=target_dt.weekday())
        end_date = target_dt

    elif period == "M":
        # Месяц: с 1-го числа по указанную дату
        start_date = target_dt.replace(day=1)
        end_date = target_dt

    elif period == "Y":
        # Год: с 1 января по указанную дату
        start_date = target_dt.replace(month=1, day=1)
        end_date = target_dt

    elif period == "ALL":
        # Все данные: с самой ранней даты по указанную дату
        start_date = df["Дата операции"].min().normalize()
        end_date = target_dt

    else:
        error_msg = f"Неизвестный период: {period}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    # Фильтруем по нормализованным датам
    mask = (df["Дата операции"].dt.normalize() >= start_date) & (df["Дата операции"].dt.normalize() <= end_date)
    filtered_df = df.loc[mask].copy()

    logger.info(f"Фильтрация завершена: {len(filtered_df)} записей за период {period}")

    return filtered_df
