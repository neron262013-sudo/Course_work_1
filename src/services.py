import json
import logging
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

logger = logging.getLogger("cashback")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(f"{BASE_DIR}/logs/cashback.log", mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s:%(filename)s:%(levelname)s: %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def user_data(data_file: str) -> list[dict]:
    """
    Загружает транзакции из Excel-файла.

    Args:
        data_file (str): имя Excel-файла.

    Returns:
        list[dict]: список транзакций.
    """

    logger.info("Начало работы функции user_data")
    full_path = BASE_DIR / f"data/{data_file}"

    # Читаем Excel в DataFrame
    transactions_data = pd.read_excel(full_path)
    logger.info(f"Файл {data_file} загружен")

    # Форматируем дату в формат даты
    transactions_data["Дата платежа"] = pd.to_datetime(
        transactions_data["Дата платежа"], dayfirst=True, errors="coerce"
    )
    logger.info("'Дата платежа' преобразован в формат даты")

    # Форматируем кэшбэк в числовой формат. Если не получится, то ставим 0.
    transactions_data["Кэшбэк"] = pd.to_numeric(transactions_data["Кэшбэк"], errors="coerce").fillna(0)

    # Заполняем пустые категории значением по умолчанию
    transactions_data["Категория"] = transactions_data["Категория"].fillna("Неизвестно")
    logger.info(f"Данные преобразованы в список словарей")

    # Преобразуем в список словарей и возвращаем результат
    logger.info("Файл прочитан. Конец работы функции user_data")
    return transactions_data.to_dict(orient='records')


def favorable_cashback(data: list[dict], year: int, month: int) -> str:
    """
    Считает суммарный кешбэк по категориям за указанный месяц и год.

    Args:
        data (list[dict]): список транзакций.
        year (int): год для анализа.
        month (int): месяц для анализа.

    Returns:
        str: JSON с суммами кешбэка по категориям, отсортированный по убыванию.
    """

    logger.info("Начало работы функции favorable_cashback")

    # Фильтрация по году и месяцу
    filtered = filter(
        lambda t: t["Дата платежа"].year == year and t["Дата платежа"].month == month,
        data
    )
    logger.info(f"Транзакции отфильтрованы по году={year} и месяцу={month}")

    # Берем категорию и кешбэк
    mapped = map(
        lambda t: (t["Категория"], t["Кэшбэк"]),
        filtered
    )
    logger.info("Транзакции преобразованы в (категория, кешбэк)")

    # Суммируем кэшбэк по категориям
    result = {}
    for category, cashback in mapped:
        result[category] = result.get(category, 0) + cashback
    logger.info("Суммирование кешбэка по категориям завершено")

    # Оставляем значения больше 0 и сортируем по убыванию
    sorted_result = dict(
        sorted(
            ((category, cashback) for category, cashback in result.items() if cashback > 0),
            key=lambda item: item[1],
            reverse=True
        )
    )
    logger.info("Результат отсортирован и отфильтрован по положительным значениям")

    # Возвращаем json c суммами кэшбэка по категориям
    logger.info("Работа функции успешна. Конец работы функции favorable_cashback")
    return json.dumps(sorted_result, ensure_ascii=False, indent=4)


# data = user_data("operations.xlsx")
# print(favorable_cashback(data, 2019, 9))
