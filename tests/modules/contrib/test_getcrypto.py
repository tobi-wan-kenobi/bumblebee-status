import pytest
from unittest import TestCase, mock

pytest.importorskip("requests")

pytest.importorskip("requests.exceptions")

import core.config
import modules.contrib.getcrypto


def build_module(params=[]):
    config = core.config.Config(["-p"] + params if params else [])
    return modules.contrib.getcrypto.Module(config=config, theme=None)


def ticker(pair, ask, bid):
    response = mock.Mock()
    response.json.return_value = {
        "error": [],
        "result": {pair: {"a": [ask, "1", "1.000"], "b": [bid, "1", "1.000"]}},
    }
    return response


def fake_kraken(url, *args, **kwargs):
    pairs = {
        "xbtusd": ticker("XXBTZUSD", "50000.0", "49990.0"),
        "ethusd": ticker("XETHZUSD", "3000.0", "2990.0"),
        "ltcusd": ticker("XLTCZUSD", "40.0", "39.0"),
        "nanousd": ticker("NANOUSD", "0.220000", "0.219000"),
    }
    return pairs[url.split("pair=")[1]]


def test_load_module():
    __import__("modules.contrib.getcrypto")


class GetcryptoTest(TestCase):
    @mock.patch("requests.get", side_effect=fake_kraken)
    def test_nano_price_from_kraken(self, get_mock):
        assert (
            modules.contrib.getcrypto.getfromkrak("Nano", "usd") == "Nano: 0.2195"
        )
        get_mock.assert_called_with(
            "https://api.kraken.com/0/public/Ticker?pair=nanousd"
        )

    @mock.patch("requests.get", side_effect=fake_kraken)
    def test_nano_is_off_by_default(self, get_mock):
        module = build_module()
        module.update()
        assert module.curprice(None) == "Btc: 49995. Eth: 2995.0 Ltc: 39.5"

    @mock.patch("requests.get", side_effect=fake_kraken)
    def test_nano_only(self, get_mock):
        module = build_module(
            [
                "getcrypto.getbtc=0",
                "getcrypto.geteth=0",
                "getcrypto.getltc=0",
                "getcrypto.getnano=1",
            ]
        )
        module.update()
        assert module.curprice(None) == "Nano: 0.2195"
