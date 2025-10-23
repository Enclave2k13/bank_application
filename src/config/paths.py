import os
from pathlib import Path

# Базовые пути
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"

# Пути к файлам
OPERATIONS_FILE = DATA_DIR / "operations.xlsx"
USER_SETTINGS_FILE = BASE_DIR / "user_settings.json"

# Создаем директорию data если не существует
DATA_DIR.mkdir(exist_ok=True)
