import pandas as pd

from src.services import favorable_cashback, user_data
from src.reports import spending_by_category, save_report
from src.views import get_main_page_data


@save_report()
def report_food(transactions):
    return spending_by_category(transactions, category="Супермаркеты", date="10.12.2021")


def main():
    data = user_data("operations.xlsx")
    df = pd.DataFrame(data)

    print("Главная страница")
    main_page = get_main_page_data("2019-09-20 12:00:00")
    print(main_page)
    print()

    print("Кэшбэк")
    print(favorable_cashback(data, 2019, 9))
    print()

    print("Отчет")
    df_report = report_food(df)
    print(df_report.head())


if __name__ == "__main__":
    main()