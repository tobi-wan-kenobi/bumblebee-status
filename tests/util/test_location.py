import pytest
import json

import util.location


@pytest.fixture
def urllib_req(mocker):
    util.location.reset()
    return mocker.patch("util.location.urllib.request")


@pytest.fixture
def secondaryLocation():
    return {
        "country": "Middle Earth",
        "lon": "10.0",
        "lat": "20.5",
        "query": "127.0.0.1",
    }


@pytest.fixture
def primaryLocation():
    return {
        "country": "Rivia",
        "longitude": "-10.0",
        "latitude": "-23",
        "ip": "127.0.0.6",
    }


def test_primary_provider(urllib_req, primaryLocation):
    urllib_req.urlopen.return_value.read.return_value = json.dumps(primaryLocation)

    assert util.location.country() == primaryLocation["country"]
    assert util.location.coordinates() == (
        primaryLocation["latitude"],
        primaryLocation["longitude"],
    )
    assert util.location.public_ip() == primaryLocation["ip"]


def test_secondary_provider(mocker, urllib_req, secondaryLocation):
    urlopen = mocker.MagicMock()
    urlopen.read.return_value = json.dumps(secondaryLocation)
    urllib_req.urlopen.side_effect = [RuntimeError(), urlopen]

    assert util.location.country() == secondaryLocation["country"]
    assert util.location.coordinates() == (
        secondaryLocation["lat"],
        secondaryLocation["lon"],
    )
    assert util.location.public_ip() == secondaryLocation["query"]


@pytest.fixture
def ip2locationResponse():
    return {
        "ip": "8.8.8.8",
        "country_code": "US",
        "country_name": "United States of America",
        "city_name": "Mountain View",
        "latitude": 37.38605,
        "longitude": -122.08385,
    }


def test_ip2location_fallback_provider(mocker, urllib_req, ip2locationResponse):
    urlopen = mocker.MagicMock()
    urlopen.read.return_value = json.dumps(ip2locationResponse)
    urllib_req.urlopen.side_effect = [
        RuntimeError(),
        RuntimeError(),
        RuntimeError(),
        urlopen,
    ]

    assert util.location.country() == ip2locationResponse["country_name"]
    assert util.location.country_code() == ip2locationResponse["country_code"]
    assert util.location.city_name() == ip2locationResponse["city_name"]
    assert util.location.coordinates() == (
        ip2locationResponse["latitude"],
        ip2locationResponse["longitude"],
    )
    assert util.location.public_ip() == ip2locationResponse["ip"]


# vim: tabstop=8 expandtab shiftwidth=4 softtabstop=4
