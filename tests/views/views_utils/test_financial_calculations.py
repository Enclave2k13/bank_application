import pandas as pd
import pytest

from src.views.views_utils.financial_calculations import calculate_expenses
from src.views.views_utils.financial_calculations import calculate_income


@pytest.fixture
def sample_expenses_data():
    """Упрощенные данные для тестирования расходов"""
    return pd.DataFrame(
        {
            "Сумма операции": [-1000, -500, -300, -200, -150, -100, -50, -25, -10],
            "Категория": [
                "Еда",
                "Транспорт",
                "Еда",
                "Развлечения",
                "Транспорт",
                "Одежда",
                "Красота",
                "Переводы",
                "Наличные",
            ],
        }
    )


@pytest.fixture
def sample_income_data():
    """Упрощенные данные для тестирования доходов"""
    return pd.DataFrame({"Сумма операции": [50000, 10000, 5000], "Категория": ["Зарплата", "Фриланс", "Инвестиции"]})


def test_calculate_expenses_basic(sample_expenses_data):
    """Тест базового расчета расходов"""
    result = calculate_expenses(sample_expenses_data)

    # Проверяем структуру результата
    assert "total_amount" in result
    assert "main" in result
    assert "transfers_and_cash" in result

    # Сумма всех расходов (все значения стали положительными)
    assert result["total_amount"] > 0
    # Должны быть основные категории
    assert len(result["main"]) > 0
    # Переводы и наличные должны быть отдельно
    assert len(result["transfers_and_cash"]) == 2


def test_calculate_expenses_empty_data():
    """Тест расчета расходов с пустыми данными"""
    empty_df = pd.DataFrame(columns=["Сумма операции", "Категория"])

    result = calculate_expenses(empty_df)

    assert result["total_amount"] == 0
    assert result["main"] == []
    assert result["transfers_and_cash"] == []


def test_calculate_income_basic(sample_income_data):
    """Тест базового расчета доходов"""
    result = calculate_income(sample_income_data)

    # Проверяем структуру результата
    assert "total_amount" in result
    assert "main" in result

    # Сумма доходов
    assert result["total_amount"] == 65000
    # Должны быть все категории доходов
    assert len(result["main"]) == 3
    # Проверяем что категории отсортированы по убыванию
    amounts = [item["amount"] for item in result["main"]]
    assert amounts == [50000, 10000, 5000]


def test_calculate_income_empty_data():
    """Тест расчета доходов с пустыми данными"""
    empty_df = pd.DataFrame(columns=["Сумма операции", "Категория"])

    result = calculate_income(empty_df)

    assert result["total_amount"] == 0
    assert result["main"] == []
