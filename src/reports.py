from typing import Optional
from datetime import datetime

import pandas as pd
import functools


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

    copy_dataframe = transactions.copy()
    copy_dataframe['Дата платежа'] = pd.to_datetime(copy_dataframe['Дата платежа'], dayfirst=True)

    end_date = pd.to_datetime(date) if date else pd.Timestamp.today()
    start_date = end_date - pd.DateOffset(months=3)

    filter = ((copy_dataframe['Категория'] == category) &
              (copy_dataframe['Дата платежа'] >= start_date) &
              (copy_dataframe['Дата платежа'] <= end_date))

    result = copy_dataframe.loc[filter].reset_index(drop=True)

    return result

from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent

full_path = BASE_DIR / "data" / "operations.xlsx"

transactions = pd.read_excel(full_path)

print(transactions.head())

result = spending_by_category(transactions, category='Супермаркеты', date="10.12.2021")

print(result)
