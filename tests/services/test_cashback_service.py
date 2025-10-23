import pytest
from src.services.cashback_service import get_profitable_cashback_categories


@pytest.fixture
def sample_data():
    """Тестовые данные для сервиса"""
    return [
        {'Дата операции': '15.11.2021 10:00:00', 'Категория': 'Тест', 'Кэшбэк': '100'},
    ]


def test_service_positive(sample_data):
    """Позитивный тест: сервис возвращает JSON"""
    result = get_profitable_cashback_categories(sample_data, 2021, 11)

    assert isinstance(result, str)
    assert 'Тест' in result
    assert '100' in result


def test_service_negative():
    """Негативный тест: сервис с пустыми данными"""
    result = get_profitable_cashback_categories([], 2022, 1)

    assert result == '{}'  # пустой JSON


def test_service_integration(sample_data):
    """Тест интеграции: полный путь от сервиса"""
    result = get_profitable_cashback_categories(sample_data, 2021, 11)

    # Проверяем что это валидный JSON
    import json
    data = json.loads(result)
    assert isinstance(data, dict)