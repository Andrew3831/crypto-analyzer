from unittest.mock import Mock

import pytest

from utils import retry
import requests


def test_retry_success():
    func = Mock()
    func.return_value = 100

    wrapped = retry(max_attempts=3, delay=0)(func)
    result = wrapped()
    assert result == 100
    assert func.call_count == 1

def test_retry_after_errors():
    func = Mock()
    func.side_effect = [
        requests.exceptions.ConnectionError,
        requests.exceptions.ConnectionError,
        100
    ]

    wrapped = retry(max_attempts=3, delay=0)(func)
    result = wrapped()
    assert result == 100
    assert func.call_count == 3

def test_retry_exhausted():
    func = Mock()
    func.side_effect = requests.exceptions.ConnectionError

    wrapped = retry(max_attempts=3, delay=0)(func)
    with pytest.raises(requests.exceptions.ConnectionError):
        wrapped()
    assert func.call_count == 3

@pytest.mark.parametrize("max_attempts, delay", [
    (0, 2),
    (-1, 2),
    (3, -1),
])
def test_retry_invalid_parameters(max_attempts, delay):
    with pytest.raises(ValueError):
        retry(max_attempts=max_attempts, delay=delay)

def test_retry_http_error():
    response = requests.Response()
    response.status_code = 404

    error = requests.exceptions.HTTPError(response=response)
    func = Mock()
    func.side_effect = error
    wrapped = retry(max_attempts=3, delay=0)(func)
    with pytest.raises(requests.exceptions.HTTPError):
        wrapped()
    assert func.call_count == 1




