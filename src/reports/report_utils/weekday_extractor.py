import logging
import pandas as pd

logger = logging.getLogger(__name__)


def extract_weekday_from_date(date_series: pd.Series) -> pd.Series:
    """
    Извлекает названия дней недели из серии дат.

    Args:
        date_series: pandas Series с датами

    Returns:
        Series с названиями дней недели на русском
    """
    logger.info("Извлечение дней недели из дат")

    if date_series.empty:
        logger.warning("Передана пустая серия дат")
        return pd.Series([], dtype=str)

    # Проверяем что серия содержит даты
    if not pd.api.types.is_datetime64_any_dtype(date_series):
        logger.error("Переданная серия не содержит даты")
        raise ValueError("Серия должна содержать datetime данные")

    # Словарь для преобразования числового дня недели в русское название
    weekday_names = {
        0: 'Понедельник',
        1: 'Вторник',
        2: 'Среда',
        3: 'Четверг',
        4: 'Пятница',
        5: 'Суббота',
        6: 'Воскресенье'
    }

    # Извлекаем день недели (0=понедельник, 6=воскресенье)
    weekdays = date_series.dt.dayofweek.map(weekday_names)

    logger.info(f"Извлечены дни недели для {len(weekdays)} дат")
    return weekdays


def validate_weekday_series(weekday_series: pd.Series) -> bool:
    """
    Проверяет что серия содержит валидные названия дней недели.

    Args:
        weekday_series: Series с названиями дней недели

    Returns:
        True если все значения валидны, иначе False
    """
    valid_weekdays = {'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье'}

    if weekday_series.empty:
        return True

    unique_days = set(weekday_series.unique())
    is_valid = unique_days.issubset(valid_weekdays)

    if not is_valid:
        logger.warning(f"Обнаружены невалидные дни недели: {unique_days - valid_weekdays}")

    return is_valid