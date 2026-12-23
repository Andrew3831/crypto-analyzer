class CryptoAnalyzer:
    def __init__(self, coins):
        self.coins = coins

    def _valid_coins(self):
        return [
            coin for coin in self.coins
            if coin.price_change_24h is not None
        ]

    def top_gainers(self, top=3):
        coins = [
            coin for coin in self._valid_coins()
            if coin.price_change_24h > 0
        ]
        return sorted(coins, reverse=True)[:top]

    def top_losers(self, top=3):
        coins = [
            coin for coin in self._valid_coins()
            if coin.price_change_24h < 0
        ]
        return sorted(coins)[:top]

    def highest_volume(self):
        coins = [
            coin for coin in self.coins
            if coin.volume is not None
        ]

        if not coins:
            raise ValueError("Нет данных об объёме торгов")

        return max(coins, key=lambda coin: coin.volume)

    def total_market_cap(self):
        return sum(
            coin.market_cap for coin in self.coins
            if coin.market_cap is not None
        )

    def __iter__(self):
        return iter(self.coins)

    def __getitem__(self, symbol):
        for coin in self.coins:
            if coin.symbol == symbol.upper():
                return coin

        raise KeyError(symbol)