import pytest
import pandas as pd
from src.reports.report_utils.weekday_extractor import extract_weekday_from_date, validate_weekday_series


@pytest.fixture
def sample_dates():
    return pd.Series(pd.to_datetime(['2021-12-13', '2021-12-14', '2021-12-18']))


# ===== TESTS FOR extract_weekday_from_date =====
def test_extract_weekday_positive(sample_dates):
    """Тест: успешное извлечение дней недели"""
    result = extract_weekday_from_date(sample_dates)

    expected = pd.Series(['Понедельник', 'Вторник', 'Суббота'])
    pd.testing.assert_series_equal(result, expected)


def test_extract_weekday_empty():
    """Тест: пустая серия дат"""
    empty_series = pd.Series([], dtype='datetime64[ns]')

    result = extract_weekday_from_date(empty_series)

    assert len(result) == 0


def test_extract_weekday_invalid_type():
    """Тест: не datetime серия"""
    string_series = pd.Series(['2021-12-13', '2021-12-14'])

    with pytest.raises(ValueError, match="datetime данные"):
        extract_weekday_from_date(string_series)


# ===== TESTS FOR validate_weekday_series =====
def test_validate_weekday_series_positive():
    """Тест: валидная серия дней недели"""
    valid_series = pd.Series(['Понедельник', 'Пятница', 'Воскресенье'])

    assert validate_weekday_series(valid_series) == True


def test_validate_weekday_series_negative():
    """Тест: невалидная серия дней недели"""
    invalid_series = pd.Series(['Понедельник', 'InvalidDay', 'Пятница'])

    assert validate_weekday_series(invalid_series) == False


def test_validate_weekday_series_empty():
    """Тест: пустая серия"""
    empty_series = pd.Series([], dtype=str)

    assert validate_weekday_series(empty_series) == True