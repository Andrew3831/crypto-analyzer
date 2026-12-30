import json
from abc import ABC, abstractmethod
import sqlite3


class BaseStorage(ABC):
    @abstractmethod
    def save(self, results: dict) -> None:
        pass

    def close(self) -> None:
        pass



class JsonStorage(BaseStorage):
    def __init__(self, filename: str) -> None:
        self.filename = filename

    def save(self, results: dict) -> None:
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4, ensure_ascii=False)

        print(f"Отчёт сохранён в {self.filename}")


class SqliteStorage(BaseStorage):
    def __init__(
        self,
        db_path: str,
        connection: sqlite3.Connection | None = None
    ) -> None:
        self.db_path = db_path

        if connection is not None:
            self.conn = connection
        else:
            self.conn = sqlite3.connect(self.db_path)

        self._init_db()

    def save(self, results: dict) -> None:
        with self.conn:
            cursor = self.conn.execute("""
                INSERT INTO snapshots (timestamp, total_market_cap)
                VALUES (?, ?)
                """,
                (results["timestamp"], results["total_market_cap"])
            )

            snapshot_id = cursor.lastrowid

            for coin in results["coins"]:
                self.conn.execute(
                    "INSERT INTO coin_prices "
                    "(snapshot_id, name, symbol, price, "
                    "price_change_24h, volume, market_cap) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        snapshot_id,
                        coin["name"],
                        coin["symbol"],
                        coin["price"],
                        coin["price_change_24h"],
                        coin["volume"],
                        coin["market_cap"]
                    )
                )

    def _init_db(self) -> None:
        self.conn.execute("PRAGMA foreign_keys = ON")

        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    total_market_cap REAL NOT NULL
                )
                """)

            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS coin_prices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    snapshot_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    price REAL NOT NULL,
                    price_change_24h REAL NOT NULL,
                    volume REAL NOT NULL,
                    market_cap REAL NOT NULL,
                    FOREIGN KEY (snapshot_id) REFERENCES snapshots(id)
                )
                """)

    def get_coin_history(self, symbol: str) -> list:
        cursor = self.conn.execute(
            "SELECT snapshots.timestamp, coin_prices.symbol, coin_prices.price "
            "FROM snapshots "
            "JOIN coin_prices "
            "ON snapshots.id = coin_prices.snapshot_id "
            "WHERE coin_prices.symbol = ? "
            "ORDER BY snapshots.timestamp ASC",
            (symbol,)
        )
        return cursor.fetchall()

    def compare_snapshots(self, id1: int, id2: int) -> list:
        cursor = self.conn.execute(
            "SELECT old.symbol, old.price, new.price, "
            "ROUND((new.price - old.price) / NULLIF(old.price, 0) * 100, 2) AS change_percent "
            "FROM coin_prices AS old "
            "JOIN coin_prices AS new "
            "ON old.symbol = new.symbol "
            "WHERE old.snapshot_id = ? "
            "AND new.snapshot_id = ?",
            (id1, id2)
        )
        return cursor.fetchall()

    def get_top_gainers(self) -> list:
        cursor = self.conn.execute(
            "SELECT symbol, price, price_change_24h "
            "FROM coin_prices "
            "WHERE snapshot_id = (SELECT MAX(id) FROM snapshots) "
            "AND price_change_24h > 0 "
            "ORDER BY price_change_24h DESC "
            "LIMIT 5"
        )
        return cursor.fetchall()

    def get_top_losers(self) -> list:
        cursor = self.conn.execute(
            "SELECT symbol, price, price_change_24h "
            "FROM coin_prices "
            "WHERE snapshot_id = (SELECT MAX(id) FROM snapshots) "
            "AND price_change_24h < 0 "
            "ORDER BY price_change_24h ASC "
            "LIMIT 5"
        )
        return cursor.fetchall()

    def list_snapshots(self) -> list:
        cursor = self.conn.execute(
            "SELECT id, timestamp "
            "FROM snapshots "
            "ORDER BY id DESC"
        )
        return cursor.fetchall()

    def close(self) -> None:
        self.conn.close()