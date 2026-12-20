class Coin:
    def __init__(self, name, symbol, price, price_change_24h,
                 volume, market_cap):

        if price is not None and price < 0:
            raise ValueError("Цена не может быть отрицательной")

        if volume is not None and volume < 0:
            raise ValueError("Объём не может быть отрицательным")

        if market_cap is not None and market_cap < 0:
            raise ValueError("Капитализация не может быть отрицательной")

        self.name = name
        self.symbol = symbol.upper()
        self.price = price
        self.price_change_24h = price_change_24h
        self.volume = volume
        self.market_cap = market_cap

    def __str__(self):
        return f"{self.name} ({self.symbol}): ${self.price}"

    def __repr__(self):
        if self.price_change_24h is None:
            return f"Coin({self.symbol}: N/A)"

        return f"Coin({self.symbol}: {self.price_change_24h:+.2f}%)"

    def __lt__(self, other):
        if not isinstance(other, Coin):
            return NotImplemented

        if self.price_change_24h is None:
            return other.price_change_24h is not None

        if other.price_change_24h is None:
            return False

        return self.price_change_24h < other.price_change_24h

    def has_higher_market_cap(self, other):
        if self.market_cap is None or other.market_cap is None:
            raise ValueError("Нет данных о капитализации")

        return self.market_cap > other.market_cap