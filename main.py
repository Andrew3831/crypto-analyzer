
import json
import time
from datetime import datetime

import requests
from rich.console import Console
from rich.table import Table

console = Console(force_terminal=True)


# ==================== ФУНКЦИИ ====================

# Декоратор повторных попыток при ошибках запроса
def retry(max_attempts=3, delay=2):
    def decorator(func):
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
    valid_coins = sorted(valid_coins, key=get_change, reverse=True)
    top_gainers = valid_coins[:3]
    return top_gainers


# Получаем топ-3 лидеров падения
def get_top_losers(valid_coins):
    sorted_losers = sorted(valid_coins, key=get_change, reverse=False)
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


# Создаём таблицу лидеров роста
table_gainers = Table(title="Топ-3 лидера роста")

table_gainers.add_column("Название монеты", style="green")
table_gainers.add_column("Изменение за 24 часа", style="green")

for coin in top_gainers:
    table_gainers.add_row(
        coin["name"],
        str(coin["price_change_percentage_24h"])
    )

console.print(table_gainers)


# Создаём таблицу лидеров падения
table_losers = Table(title="Топ-3 лидера падения")

table_losers.add_column("Название монеты", style="red")
table_losers.add_column("Изменение за 24 часа", style="red")

for coin in top_losers:
    table_losers.add_row(
        coin["name"],
        str(coin["price_change_percentage_24h"])
    )

console.print(table_losers)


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


# Формируем список лидеров роста для отчёта
gainers_report = []

for coin in top_gainers:
    coin_data = {
        "name": coin["name"],
        "symbol": coin["symbol"],
        "change_24h": coin["price_change_percentage_24h"]
    }
    gainers_report.append(coin_data)


# Формируем список лидеров падения для отчёта
losers_report = []

for coin in top_losers:
    coin_data = {
        "name": coin["name"],
        "symbol": coin["symbol"],
        "change_24h": coin["price_change_percentage_24h"]
    }
    losers_report.append(coin_data)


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