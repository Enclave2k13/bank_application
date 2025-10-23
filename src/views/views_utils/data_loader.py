import json
from pathlib import Path
from typing import Any
from typing import Dict

import pandas as pd

from src.config.log_config import setup_logger
from src.config.paths import OPERATIONS_FILE
from src.config.paths import USER_SETTINGS_FILE

logger = setup_logger("data_loader", "data_loader.log")


def load_transaction_data(file_path: Path = OPERATIONS_FILE) -> pd.DataFrame:
    """Загружает данные транзакций из Excel-файла."""
    try:
        logger.debug(f"Загрузка данных из {file_path}")

        if not file_path.exists():
            raise FileNotFoundError(f"Файл {file_path} не найден")

        df = pd.read_excel(file_path)

        # Проверяем необходимые колонки
        required_columns = ["Дата операции", "Сумма операции", "Валюта", "Категория"]
        missing_columns = [col for col in required_columns if col not in df.columns]

        if missing_columns:
            logger.warning(f"Отсутствуют колонки: {missing_columns}")

        # Конвертируем дату
        if "Дата операции" in df.columns:
            try:
                df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")

                null_dates = df["Дата операции"].isnull().sum()
                if null_dates > 0:
                    logger.warning(f"Не удалось преобразовать {null_dates} дат")

                    # Покажем первые проблемные значения для диагностики
                    problematic = df[df["Дата операции"].isna()]["Дата операции"].head(5)
                    logger.debug(f"Проблемные значения: {problematic.tolist()}")

            except Exception as date_error:
                logger.error(f"Ошибка преобразования дат: {date_error}")
                # Пробуем альтернативный метод
                df["Дата операции"] = pd.to_datetime(df["Дата операции"], errors="coerce")

        logger.info(f"Данные загружены: {len(df)} записей")
        return df

    except Exception as e:
        logger.error(f"Ошибка загрузки данных: {e}")
        raise


def load_user_settings(file_path: Path = USER_SETTINGS_FILE) -> Dict[str, Any]:
    """Загружает пользовательские настройки из JSON-файла."""
    try:
        logger.debug(f"Загрузка настроек из {file_path}")

        if not file_path.exists():
            logger.warning("Файл настроек не найден, используются настройки по умолчанию")
            return {"user_currencies": [], "user_stocks": []}

        with open(file_path, "r", encoding="utf-8") as f:
            settings = json.load(f)

        logger.info("Настройки загружены")
        return settings

    except Exception as e:
        logger.error(f"Ошибка загрузки настроек: {e}")
        return {"user_currencies": [], "user_stocks": []}
