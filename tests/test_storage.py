import sqlite3
from copy import deepcopy

import pytest


def test_save_snapshot(sqlite_storage, snapshot_data):
    sqlite_storage.save(snapshot_data)

    result = sqlite_storage.list_snapshots()

    assert len(result) == 1
    assert result[0][0] == 1
    assert result[0][1] == snapshot_data["timestamp"]


def test_get_coin_history(sqlite_storage, snapshot_data):
    sqlite_storage.save(snapshot_data)

    result = sqlite_storage.get_coin_history("BTC")

    assert len(result) == 1
    assert result[0][0] == snapshot_data["timestamp"]
    assert result[0][1] == "BTC"
    assert result[0][2] == 95000


def test_get_top_gainers(sqlite_storage, snapshot_data):
    sqlite_storage.save(snapshot_data)

    result = sqlite_storage.get_top_gainers()

    assert len(result) == 2
    assert result[0] == ("SOL", 150, 10.0)
    assert result[1] == ("BTC", 95000, 5.0)


def test_get_top_losers(sqlite_storage, snapshot_data):
    sqlite_storage.save(snapshot_data)

    result = sqlite_storage.get_top_losers()

    assert len(result) == 1
    assert result[0] == ("ETH", 3500, -3.0)


def test_compare_snapshots(sqlite_storage, snapshot_data):
    sqlite_storage.save(snapshot_data)

    second_snapshot = deepcopy(snapshot_data)
    second_snapshot["timestamp"] = "2026-01-02 12:00:00"
    second_snapshot["coins"][0]["price"] = 104500

    sqlite_storage.save(second_snapshot)

    result = sqlite_storage.compare_snapshots(1, 2)

    assert len(result) == 3
    assert ("BTC", 95000, 104500, 10.0) in result


def test_save_rollback(sqlite_storage, snapshot_data):
    snapshot_data["coins"][1]["price"] = None

    with pytest.raises(sqlite3.IntegrityError):
        sqlite_storage.save(snapshot_data)

    assert sqlite_storage.list_snapshots() == []
    assert sqlite_storage.get_coin_history("BTC") == []


def test_foreign_key(sqlite_storage):
    with pytest.raises(sqlite3.IntegrityError):
        with sqlite_storage.conn:
            sqlite_storage.conn.execute(
                """
                INSERT INTO coin_prices
                (snapshot_id, name, symbol, price,
                 price_change_24h, volume, market_cap)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (999, "Bitcoin", "BTC", 95000, 5, 1000, 2000)
            )