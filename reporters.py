import csv
import json
from abc import ABC, abstractmethod

from rich.console import Console
from rich.table import Table


class BaseReporter(ABC):
    @abstractmethod
    def report(self, data: dict) -> None:
        pass


class JsonReporter(BaseReporter):
    def __init__(self, filename):
        self.filename = filename

    def report(self, data: dict) -> None:
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        print(f"Отчёт сохранён в {self.filename}")

class CsvReporter(BaseReporter):
    def __init__(self, filename):
        self.filename = filename

    def report(self, data: dict) -> None:
        with open(
            self.filename,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:
            writer = csv.writer(file)

            writer.writerow([
                "category",
                "name",
                "symbol",
                "price",
                "price_change_24h",
                "volume",
                "market_cap"
            ])

            for category in ["top_gainers", "top_losers"]:
                for coin in data[category]:
                    self._write_coin(writer, category, coin)

            self._write_coin(
                writer,
                "highest_volume",
                data["highest_volume"]
            )

            writer.writerow([
                "total_market_cap",
                "",
                "",
                "",
                "",
                "",
                data["total_market_cap"]
            ])

            writer.writerow([
                "timestamp",
                data["timestamp"],
                "",
                "",
                "",
                "",
                ""
            ])
        print(f"Отчёт сохранён в {self.filename}")

    def _write_coin(self, writer, category, coin):
        writer.writerow([
            category,
            coin["name"],
            coin["symbol"],
            coin["price"],
            coin["price_change_24h"],
            coin["volume"],
            coin["market_cap"]
        ])


class ConsoleReporter(BaseReporter):
    def __init__(self, console: Console):
        self.console = console

    def report(self, data: dict) -> None:
        self._display_table(
            data["top_gainers"],
            "Топ растущих монет",
            "green"
        )

        self._display_table(
            data["top_losers"],
            "Топ падающих монет",
            "red"
        )

        coin = data["highest_volume"]

        self.console.print(
            f"Максимальный объём торгов: "
            f"{coin['name']} — ${coin['volume']:,.2f}"
        )

        self.console.print(
            f"Капитализация полученных монет: "
            f"${data['total_market_cap']:,.2f}"
        )

        self.console.print(
            f"Время формирования отчёта: {data['timestamp']}"
        )

    def _display_table(self, coins, title, color):
        table = Table(title=title)

        table.add_column("Название монеты", style=color)
        table.add_column("Изменение за 24 часа", style=color)

        for coin in coins:
            table.add_row(
                coin["name"],
                f"{coin['price_change_24h']:+.2f}%"
            )

        self.console.print(table)