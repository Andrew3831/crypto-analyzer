import pytest

from providers import CoinGeckoProvider, CoinMarketCapProvider


def test_coingecko_get_coins(requests_mock, coingecko_response):
    provider = CoinGeckoProvider("https://example.com/coins")

    requests_mock.get(
        "https://example.com/coins",
        json=coingecko_response,
        status_code=200
    )

    response_data = provider.get_coins()

    assert len(response_data) == 1
    bitcoin = response_data[0]

    assert bitcoin.name == "Bitcoin"
    assert bitcoin.symbol == "BTC"
    assert bitcoin.price == 95000
    assert bitcoin.price_change_24h == 5.0
    assert bitcoin.volume == 1000000
    assert bitcoin.market_cap == 2000000


def test_coinmarketcap_get_coins(requests_mock, coinmarketcap_response):
    provider = CoinMarketCapProvider(
        "https://example.com/cmc", "test_key"
    )

    requests_mock.get(
        "https://example.com/cmc",
        json=coinmarketcap_response,
        status_code=200
    )

    response_data = provider.get_coins()

    assert len(response_data) == 1
    ethereum = response_data[0]

    assert ethereum.name == "Ethereum"
    assert ethereum.symbol == "ETH"
    assert ethereum.price == 3500
    assert ethereum.price_change_24h == -3.0
    assert ethereum.volume == 500000
    assert ethereum.market_cap == 1000000


def test_coingecko_empty_response(requests_mock):
    provider = CoinGeckoProvider("https://example.com/coins")

    requests_mock.get(
        "https://example.com/coins",
        json=[],
        status_code=200
    )

    assert provider.get_coins() == []


def test_coingecko_missing_fields(requests_mock):
    provider = CoinGeckoProvider("https://example.com/coins")

    data = [
        {
            "name": "Bitcoin",
            "symbol": "btc"
        }
    ]

    requests_mock.get(
        "https://example.com/coins",
        json=data,
        status_code=200
    )

    response_data = provider.get_coins()

    assert len(response_data) == 1
    bitcoin = response_data[0]

    assert bitcoin.price is None
    assert bitcoin.price_change_24h is None
    assert bitcoin.volume is None
    assert bitcoin.market_cap is None


def test_coingecko_invalid_response(requests_mock):
    provider = CoinGeckoProvider("https://example.com/coins")

    data = [{"symbol": "btc"}]

    requests_mock.get(
        "https://example.com/coins",
        json=data,
        status_code=200
    )

    with pytest.raises(KeyError):
        provider.get_coins()