import pytest
import json
from src.reports.report_utils.report_formatter import (
    format_spending_report,
    create_report_with_metadata,
    format_complete_report
)


# ===== TESTS FOR format_spending_report =====
def test_format_spending_report_positive():
    """Тест: успешное форматирование"""
    spending_data = {'Понедельник': 1000.5, 'Пятница': 1500.75}

    result = format_spending_report(spending_data)
    parsed = json.loads(result)

    assert parsed['Понедельник'] == 1000.5
    assert parsed['Пятница'] == 1500.75


def test_format_spending_report_empty():
    """Тест с пустыми данными"""
    result = format_spending_report({})
    parsed = json.loads(result)

    assert parsed == {}


def test_format_spending_report_sorted():
    """Тест сортировки по порядку дней недели"""
    spending_data = {'Пятница': 1500.0, 'Понедельник': 1000.0, 'Среда': 1200.0}

    result = format_spending_report(spending_data)
    parsed = json.loads(result)

    # Проверяем что ключи отсортированы по порядку дней недели (пн-вс)
    keys = list(parsed.keys())
    assert keys == ['Понедельник', 'Среда', 'Пятница']  # пн, ср, пт


# ===== TESTS FOR create_report_with_metadata =====
def test_create_report_with_metadata_positive():
    """Тест: создание отчета с метаданными"""
    spending_data = {'Понедельник': 1000.0}
    stats = {'total_transactions': 10, 'total_spent': 5000.0}

    result = create_report_with_metadata(spending_data, stats)

    assert result['report_type'] == 'spending_by_weekday'
    assert result['data'] == spending_data
    assert result['metadata'] == stats


def test_create_report_with_metadata_empty_stats():
    """Тест с пустой статистикой"""
    spending_data = {'Понедельник': 1000.0}
    stats = {}

    result = create_report_with_metadata(spending_data, stats)

    assert result['metadata'] == {}
    assert result['data'] == spending_data


def test_create_report_with_metadata_currency():
    """Тест валюты в отчете"""
    spending_data = {'Понедельник': 1000.0}
    stats = {'total_spent': 5000.0}

    result = create_report_with_metadata(spending_data, stats)

    assert result['currency'] == 'RUB'


# ===== TESTS FOR format_complete_report =====
def test_format_complete_report_with_stats():
    """Тест: полный отчет со статистикой"""
    spending_data = {'Понедельник': 1000.0, 'Пятница': 1500.0}
    stats = {'total_spent': 2500.0}

    result = format_complete_report(spending_data, stats)
    parsed = json.loads(result)

    assert parsed['report_type'] == 'spending_by_weekday'
    assert parsed['data']['Понедельник'] == 1000.0
    assert parsed['metadata']['total_spent'] == 2500.0


def test_format_complete_report_without_stats():
    """Тест без статистики"""
    spending_data = {'Понедельник': 1000.0}

    result = format_complete_report(spending_data)
    parsed = json.loads(result)

    # Без stats должен вернуться простой словарь с тратами
    assert parsed['Понедельник'] == 1000.0
    assert 'report_type' not in parsed


def test_format_complete_report_empty():
    """Тест с пустыми данными"""
    result = format_complete_report({})
    parsed = json.loads(result)

    assert parsed == {}