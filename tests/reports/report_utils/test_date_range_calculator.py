import pytest
from datetime import datetime
from src.reports.report_utils.date_range_calculator import parse_target_date, get_last_three_months_range


# ===== TESTS FOR parse_target_date =====
def test_parse_target_date_with_none():
    """Тест: парсинг при None дате"""
    result = parse_target_date(None)
    assert isinstance(result, datetime)


def test_parse_target_date_with_valid_date():
    """Тест: парсинг валидной даты"""
    result = parse_target_date("15.12.2021")
    expected = datetime(2021, 12, 15)
    assert result == expected


def test_parse_target_date_invalid_format():
    """Тест: неверный формат даты"""
    with pytest.raises(ValueError, match="Неверный формат даты"):
        parse_target_date("2021-12-15")


# ===== TESTS FOR get_last_three_months_range =====
def test_get_last_three_months_range_positive():
    """Тест: расчет диапазона 3 месяцев"""
    target_date = datetime(2021, 12, 15)
    start_date, end_date = get_last_three_months_range(target_date)

    assert start_date == datetime(2021, 10, 1)
    assert end_date == datetime(2021, 12, 15)


def test_get_last_three_months_range_year_boundary():
    """Тест: переход через год"""
    target_date = datetime(2022, 1, 15)
    start_date, end_date = get_last_three_months_range(target_date)

    assert start_date == datetime(2021, 11, 1)
    assert end_date == datetime(2022, 1, 15)


def test_get_last_three_months_range_first_day():
    """Тест: первое число месяца"""
    target_date = datetime(2021, 12, 1)
    start_date, end_date = get_last_three_months_range(target_date)

    assert start_date == datetime(2021, 10, 1)
    assert end_date == datetime(2021, 12, 1)