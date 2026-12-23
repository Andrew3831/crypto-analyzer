from unittest.mock import patch
import pytest
import typer
from main import main, create_coinmarketcap_provider
from main import main


@pytest.mark.parametrize("source, output, top", [
    ("coingecko", "console", 0),
    ("coingecko", "console", -1),
    ("unknown", "console", 3),
    ("coingecko", "unknown", 3),
])
def test_main_invalid_parameters(source, output, top):
    with pytest.raises(typer.BadParameter):
        main(source, output, top)

def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("CMC_API_KEY", raising=False)

    with pytest.raises(typer.BadParameter):
        create_coinmarketcap_provider()

@patch("main.CryptoApp.run")
def test_main_success(mock_run):
    main("coingecko", "console", 3)
    mock_run.assert_called_once_with()

