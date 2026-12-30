import pytest

from analyzer import CryptoAnalyzer


@pytest.fixture
def analyzer(coins):
    return CryptoAnalyzer(coins)


@pytest.mark.parametrize("top, expected", [
    (0, []),
    (1, ["SOL"]),
    (2, ["SOL", "BTC"]),
    (10, ["SOL", "BTC"])
])
def test_top_gainers(analyzer, top, expected):
    result = analyzer.top_gainers(top)

    assert [coin.symbol for coin in result] == expected


def test_top_losers(analyzer, ethereum):
    assert analyzer.top_losers() == [ethereum]


def test_top_losers_order(analyzer, solana, ethereum):
    solana.price_change_24h = -10.0

    assert analyzer.top_losers() == [solana, ethereum]
    assert analyzer.top_losers(1) == [solana]


def test_highest_volume(analyzer, bitcoin):
    assert analyzer.highest_volume() == bitcoin


def test_total_market_cap(analyzer):
    assert analyzer.total_market_cap() == 3500000


def test_missing_price_change(analyzer, bitcoin, solana):
    bitcoin.price_change_24h = None
    solana.price_change_24h = 0

    assert analyzer.top_gainers() == []


def test_missing_volume(analyzer, bitcoin, ethereum):
    bitcoin.volume = None

    assert analyzer.highest_volume() == ethereum


def test_all_volumes_missing(analyzer, coins):
    for coin in coins:
        coin.volume = None

    with pytest.raises(ValueError):
        analyzer.highest_volume()


def test_missing_market_cap(analyzer, bitcoin):
    bitcoin.market_cap = None

    assert analyzer.total_market_cap() == 1500000


def test_empty_collection():
    analyzer = CryptoAnalyzer([])

    assert analyzer.top_gainers() == []
    assert analyzer.top_losers() == []
    assert analyzer.total_market_cap() == 0

    with pytest.raises(ValueError):
        analyzer.highest_volume()


def test_iteration(analyzer, coins):
    assert list(analyzer) == coins


@pytest.mark.parametrize("symbol", ["BTC", "btc", "Btc"])
def test_getitem(analyzer, bitcoin, symbol):
    assert analyzer[symbol] is bitcoin


def test_getitem_unknown_symbol(analyzer):
    with pytest.raises(KeyError):
        analyzer["UNKNOWN"]