import pytest

from coin import Coin
from storage import SqliteStorage


@pytest.fixture
def bitcoin():
    return Coin("Bitcoin", "BTC", 95000, 5.0, 1000000, 2000000)


@pytest.fixture
def ethereum():
    return Coin("Ethereum", "ETH", 3500, -3.0, 500000, 1000000)


@pytest.fixture
def solana():
    return Coin("Solana", "SOL", 150, 10.0, 300000, 500000)


@pytest.fixture
def coins(bitcoin, ethereum, solana):
    return [bitcoin, ethereum, solana]

@pytest.fixture
def report_data():
    return {
        "top_gainers": [
            {
                "name": "Bitcoin",
                "symbol": "BTC",
                "price": 95000,
                "price_change_24h": 5.0,
                "volume": 1000000,
                "market_cap": 2000000
            }
        ],
        "top_losers": [],
        "highest_volume": {
            "name": "Bitcoin",
            "symbol": "BTC",
            "price": 95000,
            "price_change_24h": 5.0,
            "volume": 1000000,
            "market_cap": 2000000
        },
        "total_market_cap": 2000000,
        "timestamp": "2026-01-01 12:00:00"
    }

@pytest.fixture
def coingecko_response():
    return [
        {
            "name": "Bitcoin",
            "symbol": "btc",
            "current_price": 95000,
            "price_change_percentage_24h": 5.0,
            "total_volume": 1000000,
            "market_cap": 2000000
        }
    ]


@pytest.fixture
def coinmarketcap_response():
    return {
        "data": [
            {
                "name": "Ethereum",
                "symbol": "eth",
                "quote": {
                    "USD": {
                        "price": 3500,
                        "percent_change_24h": -3.0,
                        "volume_24h": 500000,
                        "market_cap": 1000000
                    }
                }
            }
        ]
    }
@pytest.fixture
def sqlite_storage():
    storage = SqliteStorage(":memory:")
    yield storage
    storage.close()

@pytest.fixture
def snapshot_data(report_data, coins):
    data = report_data.copy()
    data["coins"] = [vars(coin).copy() for coin in coins]
    return data
