import json
import time
from datetime import datetime
from functools import wraps

import requests
from rich.console import Console
from rich.table import Table

console = Console(force_terminal=True)


# ==================== ФУНКЦИИ ====================

# Декоратор повторных попыток при ошибках запроса
def retry(max_attempts=3, delay=2):
    def decorator(func):

        # Сохраняем имя и метаданные оригинальной функции
        @wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except requests.exceptions.RequestException as e:
                    print(e)

                    if i < max_attempts:
                        time.sleep(delay)
                    else:
                        raise

        return wrapper

    return decorator


# Получаем данные о криптовалютах
@retry(max_attempts=3, delay=2)
def get_coins():
    url = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=50&page=1"

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    coins = response.json()
    return coins


# Исключаем монеты, у которых отсутствует процент изменения
def filter_coins(coins):
    valid_coins = []

    for coin in coins:
        if coin["price_change_percentage_24h"] is not None:
            valid_coins.append(coin)

    return valid_coins


# Получаем процент изменения монеты
def get_change(coin):
    return coin["price_change_percentage_24h"]


# Получаем топ-3 лидеров роста
def get_top_gainers(valid_coins):
    valid_coins = sorted(
        valid_coins,
        key=get_change,
        reverse=True
    )

    top_gainers = valid_coins[:3]
    return top_gainers


# Получаем топ-3 лидеров падения
def get_top_losers(valid_coins):
    sorted_losers = sorted(
        valid_coins,
        key=get_change,
        reverse=False
    )

    top_losers = sorted_losers[:3]
    return top_losers


# Получаем объём торгов монеты
def get_volume(coin):
    return coin["total_volume"]


# Находим монету с максимальным объёмом торгов
def get_highest_volume(coins):
    highest_volume = max(coins, key=get_volume)
    return highest_volume


# Считаем общую рыночную капитализацию
def get_total_market_cap(coins):
    total_market_cap = 0

    for coin in coins:
        if coin["market_cap"] is not None:
            total_market_cap += coin["market_cap"]

    return total_market_cap


# Универсальная функция построения таблицы
# Принимает список монет, название таблицы и цвет
def display_table(coins, title, color):
    table = Table(title=title)

    table.add_column("Название монеты", style=color)
    table.add_column("Изменение за 24 часа", style=color)

    for coin in coins:
        table.add_row(
            coin["name"],
            str(coin["price_change_percentage_24h"])
        )

    console.print(table)


# Универсальная функция подготовки данных для отчёта
def prepare_coins_report(coins):
    coins_report = []

    for coin in coins:
        coin_data = {
            "name": coin["name"],
            "symbol": coin["symbol"],
            "change_24h": coin["price_change_percentage_24h"]
        }

        coins_report.append(coin_data)

    return coins_report


# ==================== ОСНОВНАЯ ПРОГРАММА ====================

# Загружаем данные с индикатором загрузки
with console.status("Загрузка криптовалют...", spinner="dots"):
    coins = get_coins()


# Анализируем полученные данные
valid_coins = filter_coins(coins)

top_gainers = get_top_gainers(valid_coins)
top_losers = get_top_losers(valid_coins)

highest_volume = get_highest_volume(coins)
total_market_cap = get_total_market_cap(coins)


# Выводим таблицу лидеров роста
display_table(
    top_gainers,
    "Топ-3 лидера роста",
    "green"
)


# Выводим таблицу лидеров падения
display_table(
    top_losers,
    "Топ-3 лидера падения",
    "red"
)


# Выводим объём торгов и общую капитализацию
console.print(
    f"Лидер по объёму торгов: {highest_volume['name']}",
    style="yellow"
)

console.print(
    f"Объём торгов: {highest_volume['total_volume']} USD",
    style="blue"
)

console.print(
    f"Общая капитализация: {total_market_cap} USD",
    style="green"
)


# Формируем списки монет для отчёта
gainers_report = prepare_coins_report(top_gainers)
losers_report = prepare_coins_report(top_losers)


# Получаем дату и время формирования отчёта
date = datetime.now()
date = date.strftime("%Y-%m-%d %H:%M:%S")


# Формируем итоговый словарь отчёта
report = {
    "generated_at": date,
    "total_coins_analyzed": len(coins),
    "total_market_cap_usd": total_market_cap,
    "top_gainers": gainers_report,
    "top_losers": losers_report,
    "highest_volume": {
        "name": highest_volume["name"],
        "symbol": highest_volume["symbol"],
        "volume_usd": highest_volume["total_volume"]
    }
}


# Сохраняем отчёт в JSON-файл
with open("crypto_report.json", "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4, ensure_ascii=False)