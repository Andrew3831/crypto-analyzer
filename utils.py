import time
from functools import wraps
import requests


def retry(max_attempts=3, delay=2):
    if max_attempts < 1:
        raise ValueError("Количество попыток должно быть больше 0")

    if delay < 0:
        raise ValueError("Задержка не может быть отрицательной")

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except requests.exceptions.RequestException as error:
                    if isinstance(error, requests.exceptions.HTTPError):
                        status = error.response.status_code

                        if status != 429 and status < 500:
                            raise

                    if attempt == max_attempts:
                        raise

                    print(
                        f"Ошибка запроса. "
                        f"Попытка {attempt}/{max_attempts}: {error}"
                    )

                    time.sleep(delay)

        return wrapper

    return decorator