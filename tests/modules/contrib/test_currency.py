import pytest

pytest.importorskip("requests")

pytest.importorskip("babel.numbers")

import core.config
import modules.contrib.currency


def test_load_module():
    __import__("modules.contrib.currency")


@pytest.fixture
def requested(mocker):
    """Collects the currency pairs that the module asks for."""
    pairs = []

    def get(url):
        pairs.append(tuple(p.split("=")[1] for p in url.split("?")[1].split("&")))
        return mocker.Mock(json=lambda: {"data": {"exchangeRate": "2.0"}})

    mocker.patch("modules.contrib.currency.requests.get", side_effect=get)
    return pairs


def update(mocker, country, *params):
    mocker.patch("util.location.country", return_value=country)
    args = [arg for param in params for arg in ("-p", param)]
    module = modules.contrib.currency.Module(core.config.Config(args), None)
    module.update()


@pytest.mark.parametrize(
    "country,currency",
    [("India", "INR"), ("Germany", "EUR"), ("Croatia", "EUR"), ("Sri Lanka", "LKR")],
)
def test_local_source(mocker, requested, country, currency):
    update(mocker, country, "currency.source=auto", "currency.destination=USD")

    assert requested == [(currency, "USD")]


def test_local_destination_is_part_of_the_default(mocker, requested):
    update(mocker, "India")

    assert requested == [("GBP", "USD"), ("GBP", "EUR"), ("GBP", "INR")]


@pytest.mark.parametrize("country", [None, "Rivia"])
def test_unknown_country(mocker, requested, country):
    update(mocker, country, "currency.source=auto", "currency.destination=USD")

    assert requested == [("GBP", "USD")]
