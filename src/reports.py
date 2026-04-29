from typing import Optional


import functools
import pandas as pd



def save_report(file_name: str = "expense_report_by_category.json"):
    """
    Декоратор для сохранения результата функции-отчета в JSON файл.

    Если file_name не передан, создается имя по умолчанию.
    """

    # функция-декоратор, которая принимает функцию результат которой сохраним
    def decorator(func):

        # Сохраняет метаданные из оригинальной функции.
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # выполняем переданную функцию и сохраняем в переменную результат.
            result = func(*args, **kwargs)
            # записываем результат в json файл.
            result.to_json(path_or_buf=file_name,
                           orient="records",
                           indent=4,
                           date_format='iso',
                           force_ascii=False)
            return result
        return wrapper
    return decorator


def spending_by_category(transactions: pd.DataFrame,
                         category: str,
                         date: Optional[str] = None) -> pd.DataFrame:
    """
    Траты за последние 3 месяца или за период в 3 месяца от заданного по указанной категории.

    Args:
        transactions (pd.DataFrame): датафрейм с данными.
        category (str): искомая категория.
        date (Optional[str] = None): дата конца периода.

    Returns:
        pd.DataFrame: траты по заданной категории за последние три месяца (от переданной даты или текущей)
    """

    # копируем исходный датафрейм, чтобы не затрагивать его
    copy_dataframe = transactions.copy()

    # преобразуем строки из колонки "Дата платежа" в формат даты-времени
    # и указываем, что день идет первым
    copy_dataframe['Дата платежа'] = pd.to_datetime(copy_dataframe['Дата платежа'], dayfirst=True)

    # определяем начальную и конечную даты фильтрации
    # start_date берет дату за 3 месяца от конца
    end_date = pd.to_datetime(date) if date else pd.Timestamp.today()
    start_date = end_date - pd.DateOffset(months=3)

    # создаем фильтр по категории и датам начала и конца
    dataframe_filter = ((copy_dataframe['Категория'] == category) &
              (copy_dataframe['Дата платежа'] >= start_date) &
              (copy_dataframe['Дата платежа'] <= end_date))

    # применяем фильтр и оставляем только нужные значения
    filtered_result = copy_dataframe.loc[dataframe_filter]

    # группируем траты по дате и считаем сумму за каждый день
    result = (
        filtered_result
        .groupby(filtered_result["Дата платежа"].dt.date)["Сумма платежа"]
        .sum()
        .reset_index()
    )

    result.columns = ["date", "amount"]

    # возвращаем итоговый датафрейм
    return result

# from pathlib import Path
# BASE_DIR = Path(__file__).resolve().parent.parent
#
# full_path = BASE_DIR / "data" / "operations.xlsx"
#
# transactions = pd.read_excel(full_path)
#
# @save_report()  # имя по умолчанию
# def report_food(transactions):
#     return spending_by_category(transactions, category="Супермаркеты", date="10.12.2021")
#
# df_report = report_food(transactions)
# print(df_report.head())
#
# print(transactions.head())
#
# result = spending_by_category(transactions, category='Супермаркеты', date="10.12.2021")
#
# print(result)
