from unittest.mock import Mock
import pytest
from app import CryptoApp
from analyzer import CryptoAnalyzer


def test_app_run(coins):
    provider = Mock()
    reporter = Mock()
    storage = Mock()

    provider.get_coins.return_value = coins

    app = CryptoApp(provider, reporter, CryptoAnalyzer, storage)

    app.run()

    provider.get_coins.assert_called_once_with()
    reporter.report.assert_called_once()
    storage.save.assert_called_once()

def test_app_empty_coins():
    provider = Mock()
    reporter = Mock()
    storage = Mock()

    provider.get_coins.return_value = []

    app = CryptoApp(provider, reporter, CryptoAnalyzer,storage)



    with pytest.raises(ValueError):
        app.run()

    reporter.report.assert_not_called()
    storage.save.assert_not_called()