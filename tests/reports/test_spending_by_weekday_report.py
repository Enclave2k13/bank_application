import pytest
import pandas as pd
import json
from src.reports.spending_by_weekday_report import spending_by_weekday, get_report_info


@pytest.fixture
def sample_transactions():
    """Тестовые транзакции за разные дни недели"""
    return pd.DataFrame({
        'Дата операции': pd.to_datetime([
            '2021-11-15',  # Понедельник
            '2021-11-16',  # Вторник
            '2021-11-17',  # Среда
            '2021-11-20',  # Суббота
            '2021-11-21',  # Воскресенье
            '2021-12-25'  # Суббота (доход - должен отфильтроваться)
        ]),
        'Сумма операции': [-1000, -500, -1500, -2000, -800, 3000],
        'Категория': ['Еда', 'Транспорт', 'Развлечения', 'Шоппинг', 'Кафе', 'Зарплата']
    })


@pytest.fixture
def recent_transactions():
    """Транзакции за последние 3 месяца от текущей даты"""
    today = pd.Timestamp.now()
    return pd.DataFrame({
        'Дата операции': pd.to_datetime([
            (today - pd.DateOffset(months=1)).replace(day=15),  # месяц назад
            (today - pd.DateOffset(months=2)).replace(day=20),  # 2 месяца назад
            today.replace(day=10)  # текущий месяц
        ]),
        'Сумма операции': [-1000, -500, -800],
        'Категория': ['Еда', 'Транспорт', 'Кафе']
    })


# ===== TESTS FOR spending_by_weekday =====
def test_spending_by_weekday_positive(sample_transactions):
    """Тест: успешное формирование отчета"""
    result = spending_by_weekday(sample_transactions, "25.12.2021")

    # Проверяем что это валидный JSON
    parsed = json.loads(result)

    # Проверяем структуру отчета
    assert 'report_type' in parsed
    assert 'data' in parsed
    assert 'metadata' in parsed
    assert 'currency' in parsed

    # Проверяем наличие данных (на русском) внутри ключа 'data'
    data = parsed['data']
    assert 'Понедельник' in data
    assert 'Вторник' in data
    assert 'Суббота' in data
    assert len(data) == 7  # все дни недели

    # Проверяем расчет средних
    assert data['Понедельник'] == 1000.0
    assert data['Суббота'] == 2000.0

    # Проверяем метаданные
    metadata = parsed['metadata']
    assert metadata['total_spent'] == 5800.0
    assert metadata['transaction_count'] == 5


def test_spending_by_weekday_empty_data():
    """Тест: пустые входные данные"""
    empty_df = pd.DataFrame()

    result = spending_by_weekday(empty_df, "25.12.2021")
    parsed = json.loads(result)

    # При пустых данных должен вернуть пустой словарь в data
    assert parsed == {}


def test_spending_by_weekday_no_date(recent_transactions):
    """Тест: отчет без указания даты"""
    result = spending_by_weekday(recent_transactions)

    # Должен вернуть валидный JSON даже без даты
    parsed = json.loads(result)
    assert isinstance(parsed, dict)

    # Если есть данные, проверяем структуру
    if parsed and 'error' not in parsed:
        assert 'data' in parsed
        assert 'metadata' in parsed


def test_spending_by_weekday_invalid_data():
    """Тест: некорректные данные"""
    invalid_df = "not a dataframe"

    result = spending_by_weekday(invalid_df, "25.12.2021")
    parsed = json.loads(result)

    # Должен вернуть ошибку в JSON
    assert 'error' in parsed


def test_spending_by_weekday_no_transactions_in_period():
    """Тест: нет транзакций в указанном периоде"""
    # Транзакции за 2020 год, а запрашиваем 2021
    old_transactions = pd.DataFrame({
        'Дата операции': pd.to_datetime(['2020-01-15', '2020-02-20']),
        'Сумма операции': [-1000, -500],
        'Категория': ['Еда', 'Транспорт']
    })

    result = spending_by_weekday(old_transactions, "25.12.2021")
    parsed = json.loads(result)

    # Должен вернуть пустой результат
    assert parsed == {}


def test_spending_by_weekday_only_income():
    """Тест: только доходы (без трат)"""
    income_only_df = pd.DataFrame({
        'Дата операции': pd.to_datetime(['2021-12-15', '2021-12-20']),
        'Сумма операции': [1000, 2000],  # положительные - доходы
        'Категория': ['Зарплата', 'Премия']
    })

    result = spending_by_weekday(income_only_df, "25.12.2021")
    parsed = json.loads(result)

    # Должен вернуть пустой результат (нет трат)
    assert parsed == {}


# ===== TESTS FOR get_report_info =====
def test_get_report_info_positive():
    """Тест: получение информации об отчете"""
    info = get_report_info()

    assert info['name'] == 'Траты по дням недели'
    assert 'description' in info
    assert 'version' in info
    assert 'parameters' in info


def test_get_report_info_structure():
    """Тест: структура информации об отчете"""
    info = get_report_info()

    assert isinstance(info, dict)
    assert isinstance(info['parameters'], dict)
    assert 'date' in info['parameters']


def test_get_report_info_consistent():
    """Тест: консистентность информации"""
    info1 = get_report_info()
    info2 = get_report_info()

    assert info1 == info2