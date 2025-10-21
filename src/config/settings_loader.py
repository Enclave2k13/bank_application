import json
from pathlib import Path
from typing import Any
from typing import Dict

from src.config.log_config import setup_logger
from src.config.paths import USER_SETTINGS_FILE

logger = setup_logger("settings_loader", "settings_loader.log")


def load_user_settings(file_path: Path = USER_SETTINGS_FILE) -> Dict[str, Any]:
    """Загрузка настроек из файла"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
            logger.debug("Настройки успешно загружены из {file_path}")
            return settings
    except FileNotFoundError:
        logger.warning("Файл настроек {file_path} не найден, используются настройки по умолчанию")
        return {
            "user_currencies": ["USD", "EUR"],
            "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"],
        }
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка парсинга JSON в настройках {file_path}: {e}")
        raise
    except Exception as e:
        logger.error(f"Неожиданная ошибка при загрузке настроек из {file_path}: {e}")
        raise
