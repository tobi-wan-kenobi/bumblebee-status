import glob

import pytest

import core.config
from modules.contrib.zpool import Module, parse_version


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


NAMES = ["nread", "nwritten", "reads", "writes"]


class FakeZfs:
    """The pool "tank" with counters that the test sets"""

    def __init__(self, mocker, tmp_path):
        self.proc = tmp_path / "proc/spl/kstat/zfs/tank"
        self.proc.mkdir(parents=True)
        self.version = tmp_path / "sys/module/zfs/version"
        self.version.parent.mkdir(parents=True)
        self.now = 1000.0

        def path(name):
            return name if name.startswith(str(tmp_path)) else str(tmp_path) + name

        mocker.patch(
            "modules.contrib.zpool.open",
            lambda name, mode="r": open(path(name), mode),
            create=True,
        )
        mocker.patch(
            "glob.glob",
            lambda pattern, find=glob.glob: find(path(pattern)),
        )
        mocker.patch("modules.contrib.zpool.time.monotonic", lambda: self.now)
        mocker.patch(
            "util.cli.execute",
            return_value="tank\t10G\t4G\t6G\t-\t-\t1%\t40%\t1.00x\tONLINE\t-\n",
        )

    def pool_io(self, *values):
        """Counters of ZFS 2.0 and earlier"""
        self.version.write_text("2.0.7-1\n")
        (self.proc / "io").write_text(
            "22 3 0x00 1 80 0 0\nnread    nwritten reads    writes   wtime\n"
            + " ".join(map(str, values))
            + " 0\n"
        )

    def dataset_io(self, dataset, *values):
        """Counters of ZFS 2.1 and later"""
        self.version.write_text("2.3.0-1\n")
        rows = [("dataset_name", 7, "tank/my reads")]
        rows += [(name, 4, value) for name, value in zip(NAMES, values)]
        (self.proc / "objset-{}".format(dataset)).write_text(
            "31 1 0x01 7 2160 5214787391 73405258558961\nname type data\n"
            + "".join("{:31} {:<4d} {}\n".format(*row) for row in rows)
        )


@pytest.fixture
def zfs(mocker, tmp_path):
    return FakeZfs(mocker, tmp_path)


def build_module(*params):
    args = [arg for param in params for arg in ("-p", param)]
    return Module(core.config.Config(args), None)


def texts(module):
    module.update()
    return [widget.full_text() for widget in module.widgets()]


def test_io_rates(zfs):
    module = build_module()
    zfs.pool_io(5 * 1024 ** 4, 7 * 1024 ** 4, 100000, 200000)

    # the totals since the import of the pool are not a rate
    assert texts(module) == ["tank ONL 4G/10G (60%)", "0.00B", "0.00B"]

    zfs.pool_io(5 * 1024 ** 4 + 4 * 1024 ** 2, 7 * 1024 ** 4 + 1024, 100020, 200010)
    zfs.now += 2

    assert texts(module) == ["tank ONL 4G/10G (60%)", "2.00MiB", "512.00B"]


def test_io_rates_per_dataset(zfs):
    module = build_module("zpool.ioformat={ops} {band}")
    zfs.dataset_io("0x36", 5 * 1024 ** 4, 7 * 1024 ** 4, 100000, 200000)
    zfs.dataset_io("0x183", 1000, 1000, 10, 10)

    assert texts(module) == ["tank ONL 4G/10G (60%)", "0 0.00B", "0 0.00B"]

    zfs.dataset_io("0x36", 5 * 1024 ** 4 + 1024 ** 2, 7 * 1024 ** 4, 100010, 200000)
    zfs.dataset_io("0x183", 1000 + 3 * 1024 ** 2, 1000 + 1024, 20, 20)
    zfs.now += 2

    assert texts(module) == ["tank ONL 4G/10G (60%)", "10 2.00MiB", "5 512.00B"]


def test_unmounted_dataset(zfs):
    module = build_module()
    zfs.dataset_io("0x36", 5 * 1024 ** 4, 7 * 1024 ** 4, 100000, 200000)
    module.update()
    (zfs.proc / "objset-0x36").unlink()
    zfs.now += 2

    assert texts(module) == ["tank ONL 4G/10G (60%)", "0.00B", "0.00B"]


def test_without_io(zfs):
    zfs.dataset_io("0x36", 1000, 1000, 10, 10)

    assert texts(build_module("zpool.showio=false")) == ["tank ONL 4G/10G (60%)"]
