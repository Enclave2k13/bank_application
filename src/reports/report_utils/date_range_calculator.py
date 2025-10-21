import logging
from datetime import datetime, timedelta
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

def parse_target_date(date: Optional[str] = None) -> datetime:
    """Парсит целевую дату из строки или возвращает текущую дату."""
    try:
        if date is None:
            logger.info("Дата не передана, используется текущая дата")
            return datetime.now()

        logger.info(f"Парсинг переданной даты: {date}")
        parsed_date = datetime.strptime(date, '%d.%m.%Y')
        logger.info(f"Успешно распарсена дата: {parsed_date}")
        return parsed_date

    except ValueError as e:
        logger.error(f"Ошибка парсинга даты '{date}': {e}")
        raise ValueError(f"Неверный формат даты: {date}. Ожидается 'DD.MM.YYYY'")

def get_last_three_months_range(target_date: datetime) -> Tuple[datetime, datetime]:
    """Рассчитывает диапазон дат за последние 3 месяца."""
    logger.info(f"Расчет диапазона за 3 месяца от {target_date}")

    # Конец периода - целевая дата
    end_date = target_date

    # Начало периода - 3 месяца назад
    start_date = target_date.replace(day=1)  # Первое число месяца
    for _ in range(2):  # Отступаем на 2 месяца назад
        start_date = (start_date - timedelta(days=1)).replace(day=1)

    logger.info(f"Диапазон: {start_date.strftime('%d.%m.%Y')} - {end_date.strftime('%d.%m.%Y')}")
    return start_date, end_date