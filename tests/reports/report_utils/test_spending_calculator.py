import pytest
import pandas as pd
from src.reports.report_utils.spending_calculator import (
    calculate_avg_spending_by_weekday,
    ensure_all_weekdays_represented,
    calculate_total_spending_stats
)


@pytest.fixture
def sample_spending_data():
    """Тестовые данные с тратами по дням недели"""
    return pd.DataFrame({
        'Сумма операции': [-1000, -500, -1500, -2000],
        'weekday': ['Понедельник', 'Понедельник', 'Пятница', 'Воскресенье']
    })


# ===== TESTS FOR calculate_avg_spending_by_weekday =====
def test_calculate_avg_spending_positive(sample_spending_data):
    """Тест: расчет средних трат"""
    result = calculate_avg_spending_by_weekday(sample_spending_data)

    # Проверяем расчет для понедельника: (1000 + 500) / 2 = 750
    assert result['Понедельник'] == 750.0
    assert result['Пятница'] == 1500.0
    assert result['Воскресенье'] == 2000.0


def test_calculate_avg_spending_empty():
    """Тест: пустые данные"""
    empty_df = pd.DataFrame(columns=['Сумма операции', 'weekday'])

    result = calculate_avg_spending_by_weekday(empty_df)

    assert result == {}


def test_calculate_avg_spending_missing_columns():
    """Тест: отсутствуют необходимые колонки"""
    df = pd.DataFrame({'weekday': ['Понедельник']})

    with pytest.raises(ValueError, match="колонки"):
        calculate_avg_spending_by_weekday(df)


# ===== TESTS FOR ensure_all_weekdays_represented =====
def test_ensure_all_weekdays_represented_positive():
    """Тест: добавление отсутствующих дней"""
    partial_data = {'Понедельник': 1000.0, 'Пятница': 1500.0}

    result = ensure_all_weekdays_represented(partial_data)

    assert len(result) == 7
    assert result['Вторник'] == 0.0
    assert result['Понедельник'] == 1000.0


def test_ensure_all_weekdays_represented_complete():
    """Тест: все дни уже присутствуют"""
    complete_data = {
        'Понедельник': 1000.0, 'Вторник': 500.0, 'Среда': 800.0,
        'Четверг': 600.0, 'Пятница': 1500.0, 'Суббота': 2000.0, 'Воскресенье': 1200.0
    }

    result = ensure_all_weekdays_represented(complete_data)

    assert result == complete_data


def test_ensure_all_weekdays_represented_empty():
    """Тест: пустые входные данные"""
    result = ensure_all_weekdays_represented({})

    assert len(result) == 7
    assert all(value == 0.0 for value in result.values())


# ===== TESTS FOR calculate_total_spending_stats =====
def test_calculate_total_spending_stats_positive(sample_spending_data):
    """Тест: расчет общей статистики"""
    result = calculate_total_spending_stats(sample_spending_data)

    assert result['total_spent'] == 5000.0  # 1000 + 500 + 1500 + 2000
    assert result['transaction_count'] == 4
    assert result['avg_daily_spent'] == 1250.0  # 5000 / 4


def test_calculate_total_spending_stats_empty():
    """Тест: статистика для пустых данных"""
    empty_df = pd.DataFrame()

    result = calculate_total_spending_stats(empty_df)

    assert result['total_spent'] == 0.0
    assert result['transaction_count'] == 0
    assert result['avg_daily_spent'] == 0.0


def test_calculate_total_spending_stats_single_transaction():
    """Тест: статистика для одной транзакции"""
    single_df = pd.DataFrame({
        'Сумма операции': [-1000],
        'weekday': ['Понедельник']
    })

    result = calculate_total_spending_stats(single_df)

    assert result['total_spent'] == 1000.0
    assert result['transaction_count'] == 1
    assert result['avg_daily_spent'] == 1000.0