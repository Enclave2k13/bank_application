from datetime import datetime

import pandas as pd

from src.config.log_config import setup_logger
from src.views.events_views import get_events_page_data
from src.services.cashback_service import get_profitable_cashback_categories
from src.reports.spending_by_weekday_report import spending_by_weekday

logger = setup_logger("main", "main.log")

# Глобальная переменная для хранения данных
df = None


def load_data_once():
    """Загружает данные один раз и сохраняет в глобальную переменную"""
    global df
    if df is None:
        try:
            from src.views.views_utils.data_loader import load_transaction_data
            df = load_transaction_data()
            print(f"✅ Данные загружены: {len(df)} транзакций")
        except Exception as e:
            print(f"❌ Ошибка загрузки данных: {e}")
            df = pd.DataFrame()  # Пустой DataFrame при ошибке
    return df


def test_currency_service():
    """Тестирование сервиса валют"""
    print("\n=== Тестирование сервиса валют ===")
    try:
        from src.services.currency_service import get_currency_rates

        rates = get_currency_rates()
        print(f"✅ Получено {len(rates)} валютных курсов")

        if rates:
            print("Курсы валют:")
            for rate in rates:
                print(f"   {rate['currency']}: {rate['rate']} руб.")
        else:
            print("❌ Список курсов пуст!")

    except Exception as e:
        print(f"❌ Ошибка: {e}")


def test_stock_service():
    """Тестирование сервиса акций"""
    print("\n=== Тестирование сервиса акций ===")
    try:
        from src.services.stock_service import get_stock_prices

        stocks = get_stock_prices()
        print("✅ Цены акций:")
        for stock in stocks:
            print(f"   {stock['stock']}: ${stock['price']}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


def test_data_loading():
    """Тестирование загрузки данных"""
    print("\n=== Тестирование загрузки данных ===")
    global df
    try:
        from src.views.views_utils.data_loader import load_transaction_data

        df = load_transaction_data()
        print(f"✅ Загружено {len(df)} транзакций")
        print(f"   Период: {df['Дата операции'].min()} - {df['Дата операции'].max()}")
        return df
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        df = pd.DataFrame()
        return None


def test_cashback_service():
    """Тестирование сервиса кешбэка"""
    print("\n=== Тестирование сервиса кешбэка ===")
    try:
        df = load_data_once()
        if not df.empty:
            data = df.to_dict('records')
            result = get_profitable_cashback_categories(
                data=data,
                year=2021,
                month=11
            )
            print("✅ Анализ кешбэка:")
            print(result)
        else:
            print("❌ Нет данных для анализа кешбэка")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


def test_spending_by_weekday_report():
    """Тестирование отчета по тратам по дням недели"""
    print("\n=== Тестирование отчета 'Траты по дням недели' ===")
    try:
        df = load_data_once()
        if not df.empty:
            # Тестируем с конкретной датой
            result = spending_by_weekday(df, "25.12.2021")

            # Используем стандартный json вместо pd.io.json
            import json
            report_data = json.loads(result)

            if 'data' in report_data:
                print("✅ Отчет успешно сформирован:")
                print(f"   Тип отчета: {report_data.get('report_type', 'N/A')}")
                print(f"   Валюта: {report_data.get('currency', 'N/A')}")

                # Выводим средние траты по дням
                data = report_data['data']
                print("   Средние траты по дням недели:")
                for day, amount in data.items():
                    if amount > 0:
                        print(f"     {day}: {amount} руб.")

                # Выводим метаданные
                metadata = report_data.get('metadata', {})
                print(f"   Общая статистика:")
                print(f"     Всего потрачено: {metadata.get('total_spent', 0)} руб.")
                print(f"     Количество транзакций: {metadata.get('transaction_count', 0)}")
                print(f"     Средний чек: {metadata.get('avg_daily_spent', 0)} руб.")
            else:
                print("❌ В отчете нет данных")
        else:
            print("❌ Нет данных для формирования отчета")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


def test_spending_by_weekday_current_period():
    """Тестирование отчета за период из данных"""
    print("\n=== Тестирование отчета 'Траты по дням недели' ===")
    try:
        df = load_data_once()
        if not df.empty:
            # Берем дату из данных (последняя дата в данных)
            last_date_in_data = df['Дата операции'].max()
            target_date = last_date_in_data.strftime("%d.%m.%Y")

            print(f"📅 Используется дата из данных: {target_date}")

            # Тестируем с датой из данных
            result = spending_by_weekday(df, target_date)
            import json
            report_data = json.loads(result)

            if report_data and 'data' in report_data:
                print("✅ Отчет успешно сформирован:")
                data = report_data['data']

                # Находим день с максимальными тратами
                if any(amount > 0 for amount in data.values()):
                    max_day = max(data.items(), key=lambda x: x[1])
                    print(f"   Самый затратный день: {max_day[0]} ({max_day[1]} руб.)")

                    # Выводим все дни с тратами
                    print("   Траты по дням:")
                    for day, amount in data.items():
                        if amount > 0:
                            print(f"     {day}: {amount} руб.")

                    # Выводим метаданные
                    metadata = report_data.get('metadata', {})
                    print(f"   Общая статистика:")
                    print(f"     Всего потрачено: {metadata.get('total_spent', 0)} руб.")
                    print(f"     Количество транзакций: {metadata.get('transaction_count', 0)}")
                    print(f"     Средний чек: {metadata.get('avg_daily_spent', 0)} руб.")
                else:
                    print("   Нет данных о тратах за указанный период")
            else:
                print("   Нет данных за указанный период")
        else:
            print("❌ Нет данных для формирования отчета")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

def test_spending_by_weekday_current_month():
    """Тестирование отчета за текущий период"""
    print("\n=== Тестирование отчета за текущий период ===")
    try:
        df = load_data_once()
        if not df.empty:
            # Тестируем без указания даты (текущий период)
            result = spending_by_weekday(df)
            import json
            report_data = json.loads(result)

            if report_data and 'data' in report_data:
                print("✅ Отчет за текущий период:")
                data = report_data['data']

                # Находим день с максимальными тратами
                if any(amount > 0 for amount in data.values()):
                    max_day = max(data.items(), key=lambda x: x[1])
                    print(f"   Самый затратный день: {max_day[0]} ({max_day[1]} руб.)")

                    # Выводим все дни с тратами
                    print("   Траты по дням:")
                    for day, amount in data.items():
                        if amount > 0:
                            print(f"     {day}: {amount} руб.")
                else:
                    print("   Нет данных о тратах за текущий период")
            else:
                print("   Нет данных за текущий период")
        else:
            print("❌ Нет данных для формирования отчета")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


def test_full_pipeline():
    """Полное тестирование пайплайна с выбором параметров"""
    print("\n=== Полное тестирование пайплайна ===")

    # Загружаем данные
    df = load_data_once()
    if df.empty:
        print("❌ Нет данных для анализа")
        return

    # Выбор даты
    while True:
        date_input = input("Введите дату (DD.MM.YYYY) или Enter для сегодня: ").strip()
        if not date_input:
            target_date = datetime.now().strftime("%d.%m.%Y")
            break
        try:
            datetime.strptime(date_input, "%d.%m.%Y")
            target_date = date_input
            break
        except ValueError:
            print("❌ Неверный формат даты. Используйте DD.MM.YYYY")

    # Выбор периода
    print("\nДоступные периоды:")
    print("W - Неделя (с понедельника по указанную дату)")
    print("M - Месяц (с 1 числа по указанную дату) - по умолчанию")
    print("Y - Год (с 1 января по указанную дату)")
    print("ALL - Все доступные данные")

    period_input = input("Выберите период (W/M/Y/ALL) [M]: ").strip().upper()
    period = period_input if period_input in ["W", "M", "Y", "ALL"] else "M"

    print(f"\n🔄 Запуск с параметрами: дата={target_date}, период={period}")

    try:
        # Запуск основного пайплайна
        result = get_events_page_data(target_date, period)

        # Вывод результатов
        print("\n✅ Результаты:")
        print(f"📉 Расходы: {result['expenses']['total_amount']} руб.")
        print("   Основные категории:")
        for category in result["expenses"]["main"]:
            print(f"     {category['category']}: {category['amount']} руб.")

        print(f"📈 Доходы: {result['income']['total_amount']} руб.")
        print("   Категории доходов:")
        for category in result["income"]["main"]:
            print(f"     {category['category']}: {category['amount']} руб.")

        print("💱 Курсы валют:")
        for rate in result["currency_rates"]:
            print(f"     {rate['currency']}: {rate['rate']} руб.")

        print("📊 Акции:")
        for stock in result["stock_prices"]:
            print(f"     {stock['stock']}: ${stock['price']}")

    except Exception as e:
        print(f"❌ Ошибка при выполнении пайплайна: {e}")
        import traceback
        traceback.print_exc()


def test_data_diagnostic():
    """Диагностика данных"""
    print("\n=== Диагностика данных ===")
    try:
        df = load_data_once()

        print(f"Загружено записей: {len(df)}")
        print(f"Колонки: {list(df.columns)}")
        print(f"Диапазон дат: {df['Дата операции'].min()} - {df['Дата операции'].max()}")

        # Проверим данные за 27.12.2021
        dec_27 = df[df["Дата операции"].dt.date == pd.Timestamp("2021-12-27").date()]
        print(f"\nДанные за 27.12.2021: {len(dec_27)} записей")

        if not dec_27.empty:
            print("Примеры операций:")
            for i, row in dec_27.head(3).iterrows():
                print(f"  {row['Дата операции']}: {row['Сумма операции']} руб. - {row['Категория']}")

            # Проверим суммы
            expenses = dec_27[dec_27["Сумма операции"] < 0]["Сумма операции"].sum()
            income = dec_27[dec_27["Сумма операции"] > 0]["Сумма операции"].sum()
            print(f"Расходы за день: {-expenses} руб.")
            print(f"Доходы за день: {income} руб.")

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


def interactive_menu():
    """Интерактивное меню для тестирования"""

    while True:
        print("\n" + "=" * 50)
        print("🎯 ТЕСТИРОВАНИЕ ФИНАНСОВОГО ДАШБОРДА")
        print("=" * 50)
        print("1 - Тест сервиса валют")
        print("2 - Тест сервиса акций")
        print("3 - Тест загрузки данных")
        print("4 - Тест сервиса кешбэка")
        print("5 - Тест отчета 'Траты по дням недели'")
        print("6 - Тест отчета за текущий период")
        print("7 - Полный пайплайн (с выбором параметров)")
        print("8 - Диагностика данных")
        print("9 - Выход")
        print("=" * 50)

        choice = input("Выберите опцию (1-10): ").strip()

        if choice == "1":
            test_currency_service()
        elif choice == "2":
            test_stock_service()
        elif choice == "3":
            test_data_loading()
        elif choice == "4":
            test_cashback_service()
        elif choice == "5":
            test_spending_by_weekday_report()
        elif choice == "6":
            test_spending_by_weekday_current_month()
        elif choice == "7":
            test_full_pipeline()
        elif choice == "8":
            test_data_diagnostic()
        elif choice == "9":
            test_spending_by_weekday_current_period()
        elif choice == "10":
            print("👋 До свидания!")
            break
        else:
            print("❌ Неверный выбор. Попробуйте снова.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    print("🚀 Запуск тестирования финансового дашборда")
    try:
        interactive_menu()
    except KeyboardInterrupt:
        print("\n👋 Программа завершена пользователем")
    except Exception as e:
        print(f"💥 Критическая ошибка: {e}")
        import traceback

        traceback.print_exc()