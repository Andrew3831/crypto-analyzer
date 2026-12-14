from abc import ABC, abstractmethod

import requests

from coin import Coin
from utils import retry


class BaseProvider(ABC):
    @abstractmethod
    def get_coins(self) -> list[Coin]:
        pass

    @retry(max_attempts=3, delay=2)
    def _request(self, url, params, headers=None):
        with requests.Session() as session:
            response = session.get(
                url,
                params=params,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()


class CoinGeckoProvider(BaseProvider):
    def __init__(self, url):
        self.url = url

    def get_coins(self) -> list[Coin]:
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 50,
            "page": 1
        }

        data = self._request(self.url, params)

        coins = []

        for coin in data:
            coin_obj = Coin(
                coin["name"],
                coin["symbol"],
                coin.get("current_price"),
                coin.get("price_change_percentage_24h"),
                coin.get("total_volume"),
                coin.get("market_cap")
            )
            coins.append(coin_obj)

        return coins


class CoinMarketCapProvider(BaseProvider):
    def __init__(self, url, api_key):
        self.url = url
        self.api_key = api_key

    def get_coins(self) -> list[Coin]:
        headers = {
            "X-CMC_PRO_API_KEY": self.api_key
        }

        params = {
            "start": 1,
            "limit": 50,
            "convert": "USD"
        }

        data = self._request(self.url, params, headers)

        coins = []

        for coin in data["data"]:
            usd = coin["quote"]["USD"]

            coin_obj = Coin(
                coin["name"],
                coin["symbol"],
                usd.get("price"),
                usd.get("percent_change_24h"),
                usd.get("volume_24h"),
                usd.get("market_cap")
            )
            coins.append(coin_obj)

        return coins