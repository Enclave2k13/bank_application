import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


def format_spending_report(spending_data: Dict[str, float]) -> str:
    """
    Форматирует данные о тратах в JSON строку.

    Args:
        spending_data: Словарь {день_недели: средняя_сумма}

    Returns:
        JSON строка с отформатированными данными
    """
    logger.info("Форматирование отчета в JSON")

    if not spending_data:
        logger.warning("Нет данных для форматирования")
        return json.dumps({})

    try:
        # Сортируем по порядку дней недели (пн-вс), а не по алфавиту
        weekday_order = {
            'Понедельник': 0,
            'Вторник': 1,
            'Среда': 2,
            'Четверг': 3,
            'Пятница': 4,
            'Суббота': 5,
            'Воскресенье': 6
        }

        # Сортируем словарь по порядку дней недели
        sorted_data = dict(
            sorted(
                spending_data.items(),
                key=lambda x: weekday_order.get(x[0], 7)  # 7 для неизвестных дней
            )
        )

        # Создаем красиво отформатированный JSON
        formatted_json = json.dumps(
            sorted_data,
            ensure_ascii=False,  # Поддержка кириллицы
            indent=2,  # Читаемое форматирование
        )

        logger.info("Отчет успешно отформатирован в JSON")
        logger.debug(f"JSON результат: {formatted_json}")

        return formatted_json

    except Exception as e:
        logger.error(f"Ошибка при форматировании JSON: {e}")
        return json.dumps({"error": str(e)})


def create_report_with_metadata(
        spending_data: Dict[str, float],
        stats: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Создает расширенный отчет с метаданными.

    Args:
        spending_data: Данные о тратах по дням недели
        stats: Статистика по тратам

    Returns:
        Словарь с полным отчетом
    """
    logger.info("Создание отчета с метаданными")

    # Сортируем данные по порядку дней недели
    weekday_order = {
        'Понедельник': 0, 'Вторник': 1, 'Среда': 2, 'Четверг': 3,
        'Пятница': 4, 'Суббота': 5, 'Воскресенье': 6
    }

    sorted_data = dict(
        sorted(
            spending_data.items(),
            key=lambda x: weekday_order.get(x[0], 7)
        )
    )

    report = {
        "report_type": "spending_by_weekday",
        "data": sorted_data,
        "metadata": stats,
        "currency": "RUB"
    }

    logger.debug(f"Создан отчет с метаданными: {report}")
    return report


def format_complete_report(
        spending_data: Dict[str, float],
        stats: Dict[str, Any] = None
) -> str:
    """
    Форматирует полный отчет в JSON.

    Args:
        spending_data: Данные о тратах по дням недели
        stats: Опциональная статистика

    Returns:
        JSON строка с полным отчетом
    """
    logger.info("Форматирование полного отчета")

    if stats is None:
        stats = {}

    try:
        # Создаем полный отчет
        if stats:
            complete_report = create_report_with_metadata(spending_data, stats)
        else:
            # Для простого отчета тоже сортируем по порядку дней недели
            weekday_order = {
                'Понедельник': 0, 'Вторник': 1, 'Среда': 2, 'Четверг': 3,
                'Пятница': 4, 'Суббота': 5, 'Воскресенье': 6
            }
            sorted_data = dict(
                sorted(
                    spending_data.items(),
                    key=lambda x: weekday_order.get(x[0], 7)
                )
            )
            complete_report = sorted_data

        # Форматируем в JSON
        result = json.dumps(
            complete_report,
            ensure_ascii=False,
            indent=4,  # Более глубокий отступ для читаемости
        )

        logger.info("Полный отчет отформатирован")
        return result

    except Exception as e:
        logger.error(f"Ошибка при создании полного отчета: {e}")
        return json.dumps({"error": str(e)})