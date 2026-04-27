import json
import os

from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

import requests

from src.services import user_data

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv()
all_user_data = user_data("operations.xlsx")


def load_user_settings():
    file_path = BASE_DIR / "src" / "user_settings.json"
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_greeting(date_str: str=None) -> str:

    user_datetime = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S") if date_str else datetime.now()
    hour = user_datetime.hour

    if 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def cards_summary(all_user_data: list[dict], date_str: str) -> list[dict]:

    end_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    summaries_list = []
    card_summary = {}

    for row in all_user_data:

        raw_date = row.get("Дата операции")
        if not raw_date:
            continue

        transaction_date = datetime.strptime(str(raw_date), "%d.%m.%Y %H:%M:%S")

        if not (start_date <= transaction_date <= end_date):
            continue

        if row.get("Статус") != "OK":
            continue

        card = str(row.get("Номер карты"))
        if not card or card == "nan":
            continue

        amount = float(row.get("Сумма платежа", 0))

        if amount >= 0:
            continue

        amount = abs(amount)

        if card in card_summary:
            card_summary[card] += amount
        else:
            card_summary[card] = amount

    for card, amount in card_summary.items():
        summaries_list.append(
            {
                "last_digits": card[-4:],
                "total_spent": round(amount, 2),
                "cashback": round(amount / 100, 2)
            }
        )

    return summaries_list


def top_5_transactions(all_user_data: list[dict], date_str: str) -> list[dict]:

    end_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    transactions_list = []

    for transaction in all_user_data:

        raw_date = transaction.get("Дата операции")
        if not raw_date:
            continue

        transaction_date = datetime.strptime(str(raw_date), "%d.%m.%Y %H:%M:%S")

        if not (start_date <= transaction_date <= end_date):
            continue

        if transaction.get("Статус") != "OK":
            continue

        amount = float(transaction.get("Сумма платежа", 0))

        transactions_list.append((transaction, amount))

    sorted_rows = sorted(transactions_list, key=lambda x: abs(x[1]), reverse=True)[:5]

    top_5_list = []

    for transaction, amount in sorted_rows:
        top_5_list.append({
            "date": transaction.get("Дата операции"),
            "amount": amount,
            "category": transaction.get("Категория"),
            "description": transaction.get("Описание")
        })

    return top_5_list


def get_currency_rate(currencies):
    url = "https://www.cbr-xml-daily.ru/daily_json.js"
    response = requests.get(url)
    data = response.json()

    result = []

    for currency in currencies:
        result.append({
            "currency": currency,
            "rate": round(data["Valute"][currency]["Value"], 2)
        })
    return result


def get_stock_prices(tickers):
    av_api_key = os.getenv("ALPHA_VANTAGE_API_KEY")

    stock_prices = []

    for ticker in tickers:
        url = (
            f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={ticker}&apikey={av_api_key}"
        )

        data = requests.get(url).json()
        quote = data.get("Global Quote")

        if not quote:
            continue

        price = float(quote["05. price"])

        stock_prices.append({
            "stock": ticker,
            "price": round(price, 2)
        })

    return stock_prices


def get_main_page_data(date_str: str) -> str:

    settings = load_user_settings()

    currency_rates = get_currency_rate(settings["user_currencies"])
    stock_prices = get_stock_prices(settings["user_stocks"])

    result_data = {
        "greeting": get_greeting(date_str),
        "cards": cards_summary(all_user_data, date_str),
        "top_transactions": top_5_transactions(all_user_data, date_str),
        "currency_rates": currency_rates,
        "stock_prices": stock_prices
    }

    return json.dumps(result_data, ensure_ascii=False, indent=2)


# print("GREETING:")
# print(get_greeting("2024-01-01 12:00:00"))
# print()
#
# print("CARDS:")
# print(cards_summary(all_user_data))
# print()
#
# print("TOP 5 TRANSACTIONS:")
# print(top_5_transactions(all_user_data))
# print()
#
# print("CURRENCY:")
# print(get_currency_rate())
# print()
#
# print("STOCKS:")
# print(get_stock_prices())
# print()
#
# print(json.dumps(load_user_settings(), indent=2, ensure_ascii=False))

# print(get_main_page_data("2020-10-10 10:00:00"))