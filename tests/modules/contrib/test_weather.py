import pytest
from unittest import TestCase, mock

pytest.importorskip("requests")

pytest.importorskip("requests.exceptions")

import core.config
import modules.contrib.weather


def build_module(params=None):
    args = ["-p", "weather.location=Berlin"]
    if params:
        args.extend(params)
    config = core.config.Config(args)
    return modules.contrib.weather.Module(config=config, theme=None)


def fake_weather_response(*args, **kwargs):
    response = mock.Mock()
    response.json.return_value = {
        "name": "Berlin",
        "main": {"temp": 20, "temp_min": 15, "temp_max": 25},
        "weather": [{"main": "Clear"}],
    }
    return response


def test_load_module():
    __import__("modules.contrib.weather")


class WeatherTest(TestCase):
    @mock.patch("requests.get", side_effect=fake_weather_response)
    def test_output_showcity_true_showminmax_true(self, get_mock):
        module = build_module(["weather.showcity=true", "weather.showminmax=true"])
        module.update()
        assert module.widgets()[0].full_text() == "Berlin 20°C  Hi:25°C  Lo:15°C"

    @mock.patch("requests.get", side_effect=fake_weather_response)
    def test_output_showcity_false_showminmax_true(self, get_mock):
        module = build_module(["weather.showcity=false", "weather.showminmax=true"])
        module.update()
        assert module.widgets()[0].full_text() == "20°C  Hi:25°C  Lo:15°C"

    @mock.patch("requests.get", side_effect=fake_weather_response)
    def test_output_showcity_true_showminmax_false(self, get_mock):
        module = build_module(["weather.showcity=true", "weather.showminmax=false"])
        module.update()
        assert module.widgets()[0].full_text() == "Berlin 20°C"

    @mock.patch("requests.get", side_effect=fake_weather_response)
    def test_output_showcity_false_showminmax_false(self, get_mock):
        module = build_module(["weather.showcity=false", "weather.showminmax=false"])
        module.update()
        assert module.widgets()[0].full_text() == "20°C"
