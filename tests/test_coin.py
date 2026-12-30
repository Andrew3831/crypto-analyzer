import pytest
from coin import Coin


def test_coin_creation(bitcoin):
    assert bitcoin.name == "Bitcoin"
    assert bitcoin.symbol == "BTC"
    assert bitcoin.price == 95000
    assert bitcoin.price_change_24h == 5.0
    assert bitcoin.volume == 1000000
    assert bitcoin.market_cap == 2000000

def test_coin_str(bitcoin):
    assert str(bitcoin) == 'Bitcoin (BTC): $95000'

def test_coin_repr(bitcoin):
    assert repr(bitcoin) == 'Coin(BTC: +5.00%)'

def test_coin_comparison(bitcoin, ethereum):
    assert ethereum < bitcoin

@pytest.mark.parametrize("symbol, expected", [
        ("btc", "BTC"),
        ("eTh", "ETH"),
        ("SOL", "SOL"),
        ("", "")
    ])
def test_symbol_uppercase(symbol, expected):
    coin = Coin("Test", symbol, 100, 5.0, 1000, 2000)
    assert coin.symbol == expected

def test_coin_repr_without_price_change(bitcoin):
    bitcoin.price_change_24h = None

    assert repr(bitcoin) == "Coin(BTC: N/A)"


@pytest.mark.parametrize("first, second, expected", [
    (5.0, 10.0, True),
    (10.0, 5.0, False),
    (5.0, 5.0, False),
    (None, 5.0, True),
    (5.0, None, False),
    (None, None, False)
])
def test_coin_comparison_edge_cases(bitcoin, ethereum, first, second, expected):
    bitcoin.price_change_24h = first
    ethereum.price_change_24h = second

    assert (bitcoin < ethereum) == expected


def test_coin_comparison_with_invalid_type(bitcoin):
    with pytest.raises(TypeError):
        bitcoin < 100


def test_higher_market_cap(bitcoin, ethereum):
    assert bitcoin.has_higher_market_cap(ethereum) is True
    assert ethereum.has_higher_market_cap(bitcoin) is False


@pytest.mark.parametrize("first, second", [
    (None, 1000),
    (1000, None),
    (None, None)
])
def test_missing_market_cap(bitcoin, ethereum, first, second):
    bitcoin.market_cap = first
    ethereum.market_cap = second

    with pytest.raises(ValueError):
        bitcoin.has_higher_market_cap(ethereum)

@pytest.mark.parametrize("price, volume, market_cap", [
    (-100, 1000, 2000),
    (100, -1000, 2000),
    (100, 1000, -2000)
])
def test_coin_invalid_values(price, volume, market_cap):
    with pytest.raises(ValueError):
        Coin("Bitcoin", "BTC", price, 5.0, volume, market_cap)
