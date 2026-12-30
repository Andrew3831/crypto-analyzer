from datetime import datetime
from storage import BaseStorage
from providers import BaseProvider
from reporters import BaseReporter


class CryptoApp:
    def __init__(
        self,
        provider: BaseProvider,
        reporter: BaseReporter,
        analyzer_factory,
        storage: BaseStorage,
        top: int = 3
    ):
        self.provider = provider
        self.reporter = reporter
        self.analyzer_factory = analyzer_factory
        self.storage = storage
        self.top = top

    def run(self) -> None:
        coins = self.provider.get_coins()

        if not coins:
            raise ValueError("Провайдер не вернул данные о монетах")

        analyzer = self.analyzer_factory(coins)

        gainers = analyzer.top_gainers(self.top)
        losers = analyzer.top_losers(self.top)
        highest_volume = analyzer.highest_volume()
        total_market_cap = analyzer.total_market_cap()

        data = {
            "top_gainers": self._prepare_coins(gainers),
            "top_losers": self._prepare_coins(losers),
            "highest_volume": vars(highest_volume).copy(),
            "total_market_cap": total_market_cap,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        self.reporter.report(data)
        storage_data = data.copy()
        storage_data["coins"] = self._prepare_coins(coins)
        self.storage.save(storage_data)

    def _prepare_coins(self, coins) -> list[dict]:
        result = []

        for coin in coins:
            result.append(vars(coin).copy())

        return result