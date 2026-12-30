from __future__ import annotations
import os
from typing import Annotated

import requests
import typer
from dotenv import load_dotenv
from rich.console import Console

from analyzer import CryptoAnalyzer
from app import CryptoApp
from providers import CoinGeckoProvider, CoinMarketCapProvider
from reporters import ConsoleReporter, JsonReporter, CsvReporter
from storage import JsonStorage, BaseStorage, SqliteStorage


cli = typer.Typer()

def create_coinmarketcap_provider():
    api_key = os.getenv("CMC_API_KEY")

    if not api_key:
        raise typer.BadParameter("API-ключ CMC_API_KEY не найден")

    return CoinMarketCapProvider(
        "https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest",
        api_key
    )


PROVIDERS = {
    "coingecko": lambda: CoinGeckoProvider(
        "https://api.coingecko.com/api/v3/coins/markets"
    ),
    "coinmarketcap": create_coinmarketcap_provider
}


REPORTERS = {
    "console": lambda: ConsoleReporter(Console()),
    "json": lambda: JsonReporter("crypto_report.json"),
    "csv": lambda: CsvReporter("crypto_report.csv")
}

def create_storage(storage_type: "StorageType") -> BaseStorage:
    from settings import StorageType

    if storage_type == StorageType.JSON:
        return JsonStorage("market_snapshot.json")

    elif storage_type == StorageType.SQLITE:
        return SqliteStorage("crypto.db")
    else:
        raise ValueError("Хранилище пока не поддерживается")

@cli.command()
def list_snapshots():
    storage = SqliteStorage("crypto.db")
    try:
        result = storage.list_snapshots()
        print(result)
    finally:
        storage.close()

@cli.command()
def compare_snapshots(id1: int, id2: int):
    storage = SqliteStorage("crypto.db")
    try:
        result = storage.compare_snapshots(id1, id2)
        print(result)
    finally:
        storage.close()


def main(
    source: Annotated[
        str, typer.Option(help=f"Источники: {', '.join(PROVIDERS)}")
    ] = "coingecko",
    output: Annotated[
        str, typer.Option(help=f"Форматы: {', '.join(REPORTERS)}")
    ] = "console",
    top: int = 3
):
    load_dotenv()
    from settings import Settings, StorageType
    settings = Settings()

    if top <= 0:
        raise typer.BadParameter(
            "Количество монет должно быть больше 0"
        )

    if source not in PROVIDERS:
        raise typer.BadParameter(
            f"Доступные источники: {', '.join(PROVIDERS)}"
        )

    if output not in REPORTERS:
        raise typer.BadParameter(
            f"Доступные форматы: {', '.join(REPORTERS)}"
        )

    provider = PROVIDERS[source]()
    reporter = REPORTERS[output]()
    storage = create_storage(settings.storage)

    app = CryptoApp(
        provider=provider,
        reporter=reporter,
        analyzer_factory=CryptoAnalyzer,
        storage=storage,
        top=top
    )

    try:
        app.run()

    except requests.exceptions.HTTPError as error:
        status = error.response.status_code

        if status == 401 and source == "coinmarketcap":
            typer.echo(
                "CoinMarketCap отклонил API-ключ (401)",
                err=True
            )
        else:
            typer.echo(f"Ошибка HTTP: {status}", err=True)

        raise typer.Exit(code=1)

    except requests.exceptions.RequestException:
        typer.echo(
            "Ошибка сети. Проверьте подключение к интернету.",
            err=True
        )
        raise typer.Exit(code=1)
    finally:
        storage.close()

@cli.callback(invoke_without_command=True)
def cli_main(
    ctx: typer.Context,
    source: str = "coingecko",
    output: str = "console",
    top: int = 3
):
    if ctx.invoked_subcommand is None:
        main(
            source=source,
            output=output,
            top=top)


if __name__ == "__main__":
    cli()