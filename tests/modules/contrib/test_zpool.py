import pytest

from modules.contrib.zpool import parse_version


def test_load_module():
    __import__("modules.contrib.zpool")


@pytest.mark.parametrize(
    "older, newer",
    [("0.7.13", "0.8.0"), ("0.8.0", "0.10.0"), ("0.0.0", "0.8.0"), ("0.8.6", "2.1.5")],
)
def test_parse_version_orders_numerically(older, newer):
    assert parse_version(older) < parse_version(newer)


@pytest.mark.parametrize(
    "version, before_0_8",
    [
        ("0.7.13", True),
        ("0.8.0rc1", True),
        ("0.8", False),
        ("0.8.0", False),
        ("0.10.0", False),
        ("2.1.5", False),
    ],
)
def test_parse_version_at_the_0_8_boundary(version, before_0_8):
    assert (parse_version(version) < parse_version("0.8.0")) == before_0_8
