import json

from src.services import user_data
from src.utils import (cards_summary, get_currency_rate, get_greeting, get_stock_prices, load_user_settings,
                       top_5_transactions)

all_user_data = user_data("operations.xlsx")


def get_main_page_data(date_str: str) -> str:
    """
    Формирует итоговый JSON-ответ для веб-страницы:
    - приветствие по времени
    - информацию по картам
    - топ-5 транзакций
    - курсы валют
    - цены акций
    """

    # Загружаем настройки
    settings = load_user_settings()

    # Получаем курсы валют и цены акций
    currency_rates = get_currency_rate(settings["user_currencies"])
    stock_prices = get_stock_prices(settings["user_stocks"])

    # Формируем отчет
    result_data = {
        "greeting": get_greeting(date_str),
        "cards": cards_summary(all_user_data, date_str),
        "top_transactions": top_5_transactions(all_user_data, date_str),
        "currency_rates": currency_rates,
        "stock_prices": stock_prices,
    }

    # Возвращаем в JSON
    return json.dumps(result_data, ensure_ascii=False, indent=2)
