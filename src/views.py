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
    """
    Загрузка настроек из файла user_settings.json
    """

    file_path = BASE_DIR / "src" / "user_settings.json"
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_greeting(date_str: str=None) -> str:
    """
    Возвращает приветствие в зависимости от времени суток.
    """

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
    """
    Формирует статистику по картам:
    - последние 4 цифры
    - сумма расходов
    - кешбэк
    """

    # Определяем начальную и конечную дату периода.
    end_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    summaries_list = []
    card_summary = {}

    for row in all_user_data:

        # Проверка даты транзакции
        raw_date = row.get("Дата операции")
        if not raw_date:
            continue

        transaction_date = datetime.strptime(str(raw_date), "%d.%m.%Y %H:%M:%S")

        # Фильтрация по периоду
        if not (start_date <= transaction_date <= end_date):
            continue

        # Фильтрация по успешным операциям
        if row.get("Статус") != "OK":
            continue

        card = str(row.get("Номер карты"))
        if not card or card == "nan":
            continue

        # Берём только расходы
        amount = float(row.get("Сумма платежа", 0))

        if amount >= 0:
            continue

        amount = abs(amount)

        # Суммируем расходы по каждой карте
        if card in card_summary:
            card_summary[card] += amount
        else:
            card_summary[card] = amount

    # Формирование результата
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
    """
    Возвращает топ-5 транзакций по сумме платежа.
    """

    # Начало и конец периода
    end_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    transactions_list = []


    for transaction in all_user_data:

        # Пропускаем некорректные записи
        raw_date = transaction.get("Дата операции")
        if not raw_date:
            continue

        # Преобразуем в формат даты
        transaction_date = datetime.strptime(str(raw_date), "%d.%m.%Y %H:%M:%S")

        # Фильтруем по периоду
        if not (start_date <= transaction_date <= end_date):
            continue

        # Только успешные операции
        if transaction.get("Статус") != "OK":
            continue

        amount = float(transaction.get("Сумма платежа", 0))
        transactions_list.append((transaction, amount))

    # Сортировка по значению суммы по убыванию
    sorted_rows = sorted(transactions_list, key=lambda x: abs(x[1]), reverse=True)[:5]

    top_5_list = []

    for transaction, amount in sorted_rows:

        raw_date = transaction.get("Дата операции")

        # Форматируем в dd.mm.yyyy
        formatted_date = datetime.strptime(
            str(raw_date),
            "%d.%m.%Y %H:%M:%S"
        ).strftime("%d.%m.%Y")

        top_5_list.append({
            "date": formatted_date,
            "amount": amount,
            "category": transaction.get("Категория"),
            "description": transaction.get("Описание")
        })

    return top_5_list


def get_currency_rate(currencies):
    """
    Получает курс валют через API ЦБ РФ.
    """

    url = "https://www.cbr-xml-daily.ru/daily_json.js"

    try:
        # Запрос
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

    # если API недоступно — возвращаем пустой список
    except (requests.RequestException, ValueError):
        return []

    result = []

    valute = data.get("Valute", {})

    for currency in currencies:
        try:
            # Получаем данные по валюте
            currency_data = valute.get(currency)

            # Если нет, то пропускаем
            if not currency_data:
                continue

            # Курс валюты
            rate = currency_data.get("Value")

            # Проверяем что курс число больше 0
            if isinstance(rate, (int, float)) and rate > 0:
                result.append({
                    "currency": currency,
                    "rate": round(float(rate), 2)
                })

        # Игнорируем ошибки
        except Exception:
            continue

    return result


def get_stock_prices(tickers):
    """
    Получает текущие котировки акций через API Alpha Vantage.
    """

    av_api_key = os.getenv("ALPHA_VANTAGE_API_KEY")

    stock_prices = []

    for ticker in tickers:
        url = (
            f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={ticker}&apikey={av_api_key}"
        )

        # Запрос
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        # Котировки
        quote = data.get("Global Quote", {})

        # Значение цены
        price_str = quote.get("05. price")

        # проверяем, что цена существует
        if price_str:
            price = float(price_str)

            # добавляем только значения больше 0
            if price > 0:
                stock_prices.append({
                    "stock": ticker,
                    "price": round(price, 2)
                })

    return stock_prices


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
        "stock_prices": stock_prices
    }

    # Возвращаем в JSON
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